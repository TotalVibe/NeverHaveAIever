import { DARE_CATEGORIES, QUESTIONS, SHOT_DARES_BY_LEVEL, SPICY_QUESTION_LEVELS } from './questions.js?v=20';

export const CONTENT_CSV_URL = 'https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/export?format=csv';

const CSV_HEADERS = ['type', 'category', 'level', 'tier', 'text', 'emoji'];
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

export function parseContentCsv(csv) {
  const rows = parseCsvRows(csv);
  if (rows.length < 2) throw new Error('The Google Sheet has no prompt rows yet.');

  const headers = rows[0].map((value) => value.trim().replace(/^\uFEFF/, ''));
  if (headers.length !== CSV_HEADERS.length || headers.some((value, index) => value !== CSV_HEADERS[index])) {
    throw new Error(`CSV headers must be exactly: ${CSV_HEADERS.join(', ')}.`);
  }

  const bank = createEmptyBank();
  const dareCategories = new Set(Object.keys(DARE_CATEGORIES));
  rows.slice(1).forEach((cells, rowIndex) => {
    if (cells.length !== CSV_HEADERS.length) {
      throw new Error(`CSV row ${rowIndex + 2} must have ${CSV_HEADERS.length} columns.`);
    }
    const [type, category, level, tier, text, emoji] = cells.map((value) => value.trim());
    if (!text) throw new Error(`CSV row ${rowIndex + 2} has no prompt text.`);

    if (type === 'question') {
      if (!QUESTION_CATEGORIES.has(category)) {
        throw new Error(`CSV row ${rowIndex + 2} has an unknown question category.`);
      }
      if (tier) throw new Error(`CSV row ${rowIndex + 2}: question rows cannot have a dare tier.`);
      const question = emoji ? { text, emoji } : { text };
      if (category === 'spicy') {
        if (!SPICY_LEVELS.includes(level)) {
          throw new Error(`CSV row ${rowIndex + 2} needs a valid level for spicy questions.`);
        }
        bank.questionLevels[level].push(question);
      } else {
        if (level) throw new Error(`CSV row ${rowIndex + 2}: only spicy questions can have a level.`);
        bank.questions[category].push(question);
      }
      return;
    }

    if (type !== 'dare') throw new Error(`CSV row ${rowIndex + 2} has an unknown prompt type.`);
    if (!SPICY_LEVELS.includes(level)) {
      throw new Error(`CSV row ${rowIndex + 2} needs a valid intensity for dares.`);
    }
    if (!dareCategories.has(category)) {
      throw new Error(`CSV row ${rowIndex + 2} has an unknown dare category.`);
    }
    if (level === 'unhinged' ? !DARE_TIERS.includes(tier) : Boolean(tier)) {
      throw new Error(`CSV row ${rowIndex + 2} has an invalid dare tier for ${level}.`);
    }

    const dare = { text, category };
    if (tier) dare.tier = tier;
    if (emoji) dare.emoji = emoji;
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
