const STOP_WORDS = new Set([
  'a', 'an', 'and', 'are', 'as', 'at', 'be', 'but', 'by', 'for', 'from',
  'has', 'have', 'i', 'in', 'is', 'it', 'me', 'my', 'of', 'on', 'or',
  'our', 'the', 'their', 'them', 'this', 'to', 'us', 'we', 'with',
  'friend', 'friends', 'group', 'people'
]);

const TOKEN_GROUPS = [
  ['work', 'coworker', 'coworkers', 'colleague', 'colleagues', 'office', 'workplace', 'boss'],
  ['couple', 'couples', 'partner', 'partners', 'date', 'dates', 'dating', 'boyfriend', 'girlfriend', 'spouse', 'husband', 'wife', 'ex', 'exes'],
  ['family', 'parent', 'parents', 'sibling', 'siblings', 'brother', 'sister', 'mum', 'mom', 'dad', 'father', 'mother', 'relative', 'relatives'],
  ['man', 'men', 'male', 'guy', 'guys'],
  ['woman', 'women', 'female', 'girl', 'girls'],
  ['lgbtq', 'queer', 'gay', 'lesbian', 'bisexual', 'bi', 'trans']
];

const TOKEN_CANONICAL = new Map(
  TOKEN_GROUPS.flatMap(([canonical, ...aliases]) => [canonical, ...aliases].map((token) => [token, canonical]))
);

const AUDIENCE_KEYWORDS = {
  'Mostly men': ['men'],
  'Mostly women': ['women'],
  'LGBTQ+': ['lgbtq'],
  Couples: ['couple'],
  Coworkers: ['work'],
  Family: ['family']
};

function tokenize(value) {
  return String(value ?? '')
    .toLowerCase()
    .match(/[a-z0-9]+/g)
    ?.filter((token) => token.length > 1 && !STOP_WORDS.has(token))
    .map((token) => TOKEN_CANONICAL.get(token) ?? token) ?? [];
}

export function createCustomizationProfile(audiences = [], description = '') {
  const keywords = new Set(tokenize(description));
  audiences.forEach((audience) => {
    (AUDIENCE_KEYWORDS[audience] ?? []).forEach((keyword) => {
      tokenize(keyword).forEach((token) => keywords.add(token));
    });
  });
  return { keywords: [...keywords] };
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

export function pickWeightedPromptIndex(prompts, profile, random = Math.random) {
  if (prompts.length === 0) throw new Error('Cannot choose a prompt from an empty pool.');

  const weights = prompts.map((prompt) => 1 + scorePromptRelevance(prompt, profile) * 2);
  const totalWeight = weights.reduce((sum, weight) => sum + weight, 0);
  let selection = random() * totalWeight;

  for (let index = 0; index < weights.length; index += 1) {
    selection -= weights[index];
    if (selection < 0) return index;
  }
  return weights.length - 1;
}
