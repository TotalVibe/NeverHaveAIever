import { QUESTIONS, SHOT_DARES_BY_LEVEL, SPICY_QUESTION_LEVELS } from './questions.js?v=20';

export const CONTENT_CSV_URL = 'https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/export?format=csv';

const CSV_HEADERS = ['type', 'category', 'level', 'tier', 'text', 'emoji'];
// One checkbox column per group; a row with none ticked is for everyone
const GROUP_HEADERS = ['boys', 'girls', 'lesbians', 'gays', 'couples', 'families', 'coworkers'];
// The previous sheet format: one optional `tags` column. Read until the sheet is switched over.
const LEGACY_TAG_HEADER = 'tags';
const LEGACY_TAG_GROUPS = {
  'audience:men': ['boys', 'gays'],
  'audience:women': ['girls', 'lesbians'],
  'audience:lesbian_women': ['lesbians'],
  'audience:queer_women': ['lesbians'],
  'combo:lgbtq_women': ['lesbians'],
  'audience:gay_men': ['gays'],
  'audience:queer_men': ['gays'],
  'combo:lgbtq_men': ['gays'],
  'audience:couples': ['couples'],
  'audience:family': ['families'],
  'context:family_dynamics': ['families'],
  'context:parenting': ['families'],
  'audience:coworkers': ['coworkers'],
  'context:workplace': ['coworkers']
};
const QUESTION_CATEGORIES = new Set(['spicy', 'cringe', 'party', 'wholesome']);
const SPICY_LEVELS = ['cheeky', 'spicy', 'unhinged'];
const DARE_TIERS = ['sexual', 'chaotic', 'safe'];

function parseCsvRows(csv) {
  const rows = [];
  let row = [];
  let cell = '';
  let inQuotes = false;

  for (let i = 0; i < csv.length; i += 1) {
    const char = csv[i];
    if (inQuotes) {
      if (char === '"' && csv[i + 1] === '"') {
        cell += '"';
        i += 1;
      } else if (char === '"') {
        inQuotes = false;
      } else {
        cell += char;
      }
    } else if (char === '"' && cell.length === 0) {
      inQuotes = true;
    } else if (char === ',') {
      row.push(cell);
      cell = '';
    } else if (char === '\n' || char === '\r') {
      if (char === '\r' && csv[i + 1] === '\n') i += 1;
      row.push(cell);
      if (row.some((value) => value.trim() !== '')) rows.push(row);
      row = [];
      cell = '';
    } else {
      cell += char;
    }
  }

  if (inQuotes) throw new Error('CSV contains an unclosed quoted field.');
  row.push(cell);
  if (row.some((value) => value.trim() !== '')) rows.push(row);
  return rows;
}

function createEmptyBank() {
  return {
    questionLevels: Object.fromEntries(SPICY_LEVELS.map((level) => [level, []])),
    questions: { cringe: [], party: [], wholesome: [] },
    daresByLevel: Object.fromEntries(SPICY_LEVELS.map((level) => [level, []]))
  };
}

function validateCompleteBank(bank) {
  const missing = [];
  for (const level of SPICY_LEVELS) {
    if (bank.questionLevels[level].length === 0) missing.push(`spicy questions (${level})`);
    if (bank.daresByLevel[level].length === 0) missing.push(`dares (${level})`);
  }
  for (const category of ['cringe', 'party', 'wholesome']) {
    if (bank.questions[category].length === 0) missing.push(`${category} questions`);
  }
  for (const tier of DARE_TIERS) {
    if (!bank.daresByLevel.unhinged.some((dare) => dare.tier === tier)) {
      missing.push(`unhinged ${tier} dares`);
    }
  }
  if (missing.length) {
    throw new Error(`CSV is missing required prompt groups: ${missing.join(', ')}.`);
  }
}

function parseGroupFlag(value, groupName, rowNumber) {
  const flag = value.toUpperCase();
  if (flag === '' || flag === 'FALSE') return false;
  if (flag === 'TRUE') return true;
  throw new Error(`CSV row ${rowNumber}: "${groupName}" must be a checkbox (TRUE or FALSE).`);
}

function legacyTagGroups(rawTags) {
  const tags = rawTags.split('|').map((tag) => tag.trim());
  const groups = new Set(tags.flatMap((tag) => LEGACY_TAG_GROUPS[tag] ?? []));
  if (tags.includes('audience:lgbtq') && !tags.some((tag) => tag.includes('queer_') || tag.includes('lesbian_') || tag.includes('gay_') || tag.startsWith('combo:lgbtq_'))) {
    groups.add('lesbians');
    groups.add('gays');
  }
  return [...groups];
}

export function parseContentCsv(csv) {
  const rows = parseCsvRows(csv);
  if (rows.length < 2) throw new Error('The Google Sheet has no prompt rows yet.');

  const headers = rows[0].map((value) => value.trim().replace(/^\uFEFF/, ''));
  const sameHeaders = (expected) => headers.length === expected.length
    && expected.every((value, index) => headers[index] === value);
  const groupColumns = sameHeaders([...CSV_HEADERS, ...GROUP_HEADERS]);
  const legacyTags = sameHeaders([...CSV_HEADERS, LEGACY_TAG_HEADER]);
  if (!groupColumns && !legacyTags && !sameHeaders(CSV_HEADERS)) {
    throw new Error(`CSV headers must be exactly: ${[...CSV_HEADERS, ...GROUP_HEADERS].join(', ')}.`);
  }
  const columnCount = headers.length;

  const bank = createEmptyBank();
  rows.slice(1).forEach((rowCells, rowIndex) => {
    const rowNumber = rowIndex + 2;
    if (rowCells.length > columnCount) {
      throw new Error(`CSV row ${rowNumber} must have ${columnCount} columns.`);
    }
    // Sheets can leave off empty trailing cells
    const cells = [...rowCells, ...Array(columnCount - rowCells.length).fill('')].map((value) => value.trim());
    const [type, category, level, tier, text, emoji] = cells;
    if (!text) throw new Error(`CSV row ${rowNumber} has no prompt text.`);

    let groups = [];
    if (groupColumns) {
      groups = GROUP_HEADERS.filter((group, index) => parseGroupFlag(cells[CSV_HEADERS.length + index], group, rowNumber));
    } else if (legacyTags) {
      groups = legacyTagGroups(cells[CSV_HEADERS.length]);
    }

    if (type === 'question') {
      if (!QUESTION_CATEGORIES.has(category)) {
        throw new Error(`CSV row ${rowNumber} has an unknown question category.`);
      }
      if (tier) throw new Error(`CSV row ${rowNumber}: question rows cannot have a dare tier.`);
      const question = { text };
      if (emoji) question.emoji = emoji;
      if (groups.length) question.groups = groups;
      if (category === 'spicy') {
        if (!SPICY_LEVELS.includes(level)) {
          throw new Error(`CSV row ${rowNumber} needs a valid level for spicy questions.`);
        }
        bank.questionLevels[level].push(question);
      } else {
        if (level) throw new Error(`CSV row ${rowNumber}: only spicy questions can have a level.`);
        bank.questions[category].push(question);
      }
      return;
    }

    if (type !== 'dare') throw new Error(`CSV row ${rowNumber} has an unknown prompt type.`);
    if (!SPICY_LEVELS.includes(level)) {
      throw new Error(`CSV row ${rowNumber} needs a valid intensity for dares.`);
    }
    if (level === 'unhinged' ? !DARE_TIERS.includes(tier) : Boolean(tier)) {
      throw new Error(`CSV row ${rowNumber} has an invalid dare tier for ${level}.`);
    }

    // Dares no longer have a category: the sheet's category cell is ignored
    const dare = { text };
    if (tier) dare.tier = tier;
    if (emoji) dare.emoji = emoji;
    if (groups.length) dare.groups = groups;
    bank.daresByLevel[level].push(dare);
  });

  validateCompleteBank(bank);
  return bank;
}

export function createBundledPromptBank() {
  return {
    questionLevels: Object.fromEntries(
      SPICY_LEVELS.map((level) => [level, SPICY_QUESTION_LEVELS[level].map((question) => (
        typeof question === 'string' ? { text: question } : { ...question }
      ))])
    ),
    questions: Object.fromEntries(
      ['cringe', 'party', 'wholesome'].map((category) => [
        category,
        QUESTIONS[category].map((question) => (
          typeof question === 'string' ? { text: question } : { ...question }
        ))
      ])
    ),
    daresByLevel: Object.fromEntries(
      SPICY_LEVELS.map((level) => [level, SHOT_DARES_BY_LEVEL[level].map((dare) => ({ ...dare }))])
    )
  };
}

export async function loadPromptBank() {
  const fallback = createBundledPromptBank();
  let timeout;
  try {
    const controller = new AbortController();
    timeout = setTimeout(() => controller.abort(), 10000);
    const response = await fetch(CONTENT_CSV_URL, {
      cache: 'no-store',
      signal: controller.signal
    });
    if (!response.ok) throw new Error(`Google Sheets returned HTTP ${response.status}.`);
    return parseContentCsv(await response.text());
  } catch (error) {
    console.error('Could not load the Google Sheet prompt bank; using bundled prompts instead.', error);
    return fallback;
  } finally {
    if (timeout !== undefined) clearTimeout(timeout);
  }
}
