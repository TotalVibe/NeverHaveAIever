const STOP_WORDS = new Set([
  'a', 'an', 'and', 'are', 'as', 'at', 'be', 'but', 'by', 'for', 'from',
  'has', 'have', 'i', 'in', 'is', 'it', 'me', 'my', 'of', 'on', 'or',
  'our', 'the', 'their', 'them', 'this', 'to', 'us', 'we', 'with',
  'group', 'people'
]);

const TOKEN_GROUPS = [
  ['work', 'coworker', 'coworkers', 'colleague', 'colleagues', 'office', 'workplace', 'boss'],
  ['couple', 'couples', 'partner', 'partners', 'date', 'dates', 'dating', 'boyfriend', 'girlfriend', 'spouse', 'husband', 'wife', 'ex', 'exes'],
  ['family', 'sibling', 'siblings', 'brother', 'sister', 'mum', 'mom', 'dad', 'father', 'mother', 'relative', 'relatives'],
  ['parent', 'parents', 'parenting'],
  ['child', 'children'],
  ['kid', 'kids'],
  ['friend', 'friends'],
  ['men', 'man', 'male', 'guy', 'guys'],
  ['women', 'woman', 'female', 'girl', 'girls'],
  ['lesbian', 'lesbians'],
  ['gay', 'gays'],
  ['lgbtq', 'queer', 'bisexual', 'bisexuals', 'bi', 'trans', 'transgender']
];

const TOKEN_CANONICAL = new Map(
  TOKEN_GROUPS.flatMap(([canonical, ...aliases]) => [canonical, ...aliases].map((token) => [token, canonical]))
);

const AUDIENCE_KEYWORDS = {
  'Mostly men': { keyword: 'men', tag: 'audience:men' },
  'Mostly women': { keyword: 'women', tag: 'audience:women' },
  'LGBTQ+': { keyword: 'lgbtq', tag: 'audience:lgbtq' },
  Couples: { keyword: 'couple', tag: 'audience:couples', contextTag: 'context:dating' },
  Coworkers: { keyword: 'work', tag: 'audience:coworkers', contextTag: 'context:workplace' },
  Family: { keyword: 'family', tag: 'audience:family', contextTag: 'context:family_dynamics' }
};

const DESCRIPTION_CONTEXTS = [
  { tag: 'context:dating', keywords: ['couple'] },
  { tag: 'context:workplace', keywords: ['work'] },
  { tag: 'context:family_dynamics', keywords: ['family'] },
  { tag: 'context:parenting', keywords: ['parent', 'kid', 'child'] },
  { tag: 'context:friendship', keywords: ['friend'] },
  { tag: 'context:group_chat', keywords: ['groupchat'] }
];
const PARENTING_KEYWORDS = new Set(['parent', 'kid', 'child']);

function tokenize(value) {
  const normalized = String(value ?? '').toLowerCase();
  const rawTokens = normalized
    .match(/[a-z0-9]+/g)
    ?.filter((token) => token.length > 1 && !STOP_WORDS.has(token)) ?? [];
  const tokens = new Set(rawTokens.map((token) => TOKEN_CANONICAL.get(token) ?? token));
  if (/\bgroup\s+chat\b|\bgroupchat\b/.test(normalized)) tokens.add('groupchat');
  if (tokens.has('lesbian')) {
    tokens.add('lgbtq');
    tokens.add('women');
  }
  if (tokens.has('gay') || tokens.has('lgbtq')) tokens.add('lgbtq');
  return [...tokens];
}

export function createCustomizationProfile(audiences = [], description = '') {
  const descriptionKeywords = tokenize(description);
  const keywords = new Set(descriptionKeywords);
  const tags = new Set();
  const exactTags = new Set();
  const excludedTags = new Set();
  const audienceSet = new Set();

  audiences.forEach((audience) => {
    const option = AUDIENCE_KEYWORDS[audience];
    if (!option) return;
    keywords.add(option.keyword);
    tags.add(option.tag);
    if (option.contextTag) tags.add(option.contextTag);
    audienceSet.add(option.keyword);
  });

  const descriptionAudiences = {
    men: 'audience:men',
    women: 'audience:women',
    couple: 'audience:couples',
    work: 'audience:coworkers',
    family: 'audience:family',
    lgbtq: 'audience:lgbtq'
  };
  descriptionKeywords.forEach((keyword) => {
    if (descriptionAudiences[keyword]) {
      tags.add(descriptionAudiences[keyword]);
      audienceSet.add(keyword);
    }
  });
  DESCRIPTION_CONTEXTS.forEach(({ tag, keywords: contextKeywords }) => {
    if (contextKeywords.some((keyword) => descriptionKeywords.includes(keyword))) tags.add(tag);
  });

  const targetsQueerWomen = audienceSet.has('lgbtq') && audienceSet.has('women');
  const targetsQueerMen = audienceSet.has('lgbtq') && audienceSet.has('men');

  if (targetsQueerWomen) {
    tags.add('audience:queer_women');
    tags.add('audience:lesbian_women');
    exactTags.add('audience:queer_women');
    exactTags.add('combo:lgbtq_women');
  }
  if (targetsQueerMen) {
    tags.add('audience:queer_men');
    tags.add('audience:gay_men');
    exactTags.add('audience:queer_men');
    exactTags.add('combo:lgbtq_men');
  }
  if (targetsQueerWomen && !targetsQueerMen) {
    ['audience:queer_men', 'audience:gay_men', 'combo:lgbtq_men']
      .forEach((tag) => excludedTags.add(tag));
  } else if (targetsQueerMen && !targetsQueerWomen) {
    ['audience:queer_women', 'audience:lesbian_women', 'combo:lgbtq_women']
      .forEach((tag) => excludedTags.add(tag));
  }
  if (audienceSet.has('lgbtq') && audienceSet.has('work')) {
    exactTags.add('combo:lgbtq_coworkers');
  }
  if (audienceSet.has('family') && audienceSet.has('couple')) {
    tags.add('context:parenting');
    tags.add('combo:family_couples');
    exactTags.add('combo:family_couples');
  }

  if (descriptionKeywords.includes('lesbian')) {
    tags.add('audience:lesbian_women');
    exactTags.add('audience:lesbian_women');
  }
  if (descriptionKeywords.includes('gay') && descriptionKeywords.includes('men')) {
    tags.add('audience:gay_men');
    exactTags.add('audience:gay_men');
  }

  const allowsParenting = (audienceSet.has('family') && audienceSet.has('couple'))
    || descriptionKeywords.some((keyword) => PARENTING_KEYWORDS.has(keyword));
  return {
    keywords: [...keywords],
    tags: [...tags],
    exactTags: [...exactTags],
    excludedTags: [...excludedTags],
    allowsParenting
  };
}

export function scorePromptRelevance(prompt, profile) {
  if (!profile?.keywords?.length) return 0;
  const text = typeof prompt === 'string' ? prompt : prompt?.matchText ?? prompt?.text ?? '';
  const promptKeywords = new Set(tokenize(text));
  let score = 0;
  profile.keywords.forEach((keyword) => {
    if (promptKeywords.has(keyword)) score += 1;
  });
  return Math.min(score, 3);
}

function getPromptPriority(prompt, profile) {
  const tags = Array.isArray(prompt?.tags) ? prompt.tags : [];
  const excludedTags = new Set(profile?.excludedTags ?? []);
  if (tags.some((tag) => excludedTags.has(tag))) return -1;
  if (!profile?.allowsParenting && tags.includes('context:parenting')) return -1;

  const exactTags = new Set(profile?.exactTags ?? []);
  if (tags.some((tag) => exactTags.has(tag))) return 3;

  const profileTags = new Set(profile?.tags ?? []);
  if (tags.some((tag) => profileTags.has(tag) && !tag.startsWith('custom:'))) return 2;
  if (scorePromptRelevance(prompt, profile) > 0) return 1;
  return 0;
}

export function pickWeightedPromptIndex(prompts, profile, random = Math.random) {
  if (prompts.length === 0) throw new Error('Cannot choose a prompt from an empty pool.');

  const priorities = prompts.map((prompt) => getPromptPriority(prompt, profile));
  const highestPriority = Math.max(...priorities);
  if (highestPriority < 0) {
    throw new Error('No eligible prompts remain for the selected customization.');
  }
  const eligible = prompts
    .map((prompt, index) => ({ prompt, index, priority: priorities[index] }))
    .filter(({ priority }) => priority === highestPriority);
  const weights = eligible.map(({ prompt }) => 1 + scorePromptRelevance(prompt, profile) * 2);
  const totalWeight = weights.reduce((sum, weight) => sum + weight, 0);
  let selection = random() * totalWeight;

  for (let index = 0; index < eligible.length; index += 1) {
    selection -= weights[index];
    if (selection < 0) return eligible[index].index;
  }
  return eligible[eligible.length - 1].index;
}
