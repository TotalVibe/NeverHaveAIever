// Decides which prompts a group may see. The sheet ticks groups on a row; this file only
// turns the customise chips into the same groups and compares the two.
//
//  - A row with no group ticked is for everyone.
//  - A row with groups ticked is shown to a player who matches ANY of them.
//  - Identity groups (boys, girls, lesbians, gays) say who a row is written for; topic groups
//    (couples, families, coworkers) say which situation it belongs to. They work the same way,
//    so "hooked up with my boss" ticked coworkers + boys + girls reaches a coworkers group
//    and any boys or girls group, but not lesbians or gays.

// Matching rows are drawn this many times as often as everyday rows, so a chosen
// group is really felt without the general prompts disappearing.
const MATCH_WEIGHT = 3;

// The six chips stay as they are; what they mean together is decided here.
// Gender chips only count one at a time, and LGBTQ+ only counts next to one of them.
export function createCustomizationProfile(audiences = []) {
  const chips = new Set(audiences);
  const identities = new Set();
  const topics = new Set();

  const men = chips.has('Mostly men');
  const women = chips.has('Mostly women');
  const lgbtq = chips.has('LGBTQ+');
  if (men !== women) {
    identities.add(men ? (lgbtq ? 'gays' : 'boys') : (lgbtq ? 'lesbians' : 'girls'));
  }
  if (chips.has('Couples')) topics.add('couples');
  if (chips.has('Family')) topics.add('families');
  if (chips.has('Coworkers')) topics.add('coworkers');

  return { identities: [...identities], topics: [...topics] };
}

function promptGroups(prompt) {
  return Array.isArray(prompt?.groups) ? prompt.groups : [];
}

// Does this prompt suit the player? Rows without ticks suit everyone.
export function isPromptAllowed(prompt, profile) {
  const groups = promptGroups(prompt);
  if (groups.length === 0) return true;
  const playerGroups = [...(profile?.identities ?? []), ...(profile?.topics ?? [])];
  return groups.some((group) => playerGroups.includes(group));
}

export function hasAllowedPrompt(prompts, profile) {
  return prompts.some((prompt) => isPromptAllowed(prompt, profile));
}

// A prompt that names a group the player picked is drawn more often than an everyday one.
function promptWeight(prompt) {
  return promptGroups(prompt).length ? MATCH_WEIGHT : 1;
}

// Picks one prompt and returns its index in `prompts`. Prompts the player must not see are
// never picked. Everyday rows are always allowed, so the fallbacks below only matter for a
// sheet with no everyday rows left in the pool: the draw then never throws.
export function pickPromptIndex(prompts, profile, random = Math.random) {
  if (prompts.length === 0) throw new Error('Cannot choose a prompt from an empty pool.');

  let candidates = prompts.map((prompt, index) => ({ prompt, index }))
    .filter(({ prompt }) => isPromptAllowed(prompt, profile));
  if (candidates.length === 0) candidates = prompts.map((prompt, index) => ({ prompt, index }));

  const weights = candidates.map(({ prompt }) => promptWeight(prompt));
  let selection = random() * weights.reduce((sum, weight) => sum + weight, 0);
  for (let i = 0; i < candidates.length; i += 1) {
    selection -= weights[i];
    if (selection < 0) return candidates[i].index;
  }
  return candidates[candidates.length - 1].index;
}

// Picks `count` different prompts (for the three dare cards).
export function pickDistinctPrompts(prompts, profile, count, random = Math.random) {
  const remaining = [...prompts];
  const picked = [];
  while (picked.length < count && remaining.length > 0) {
    picked.push(remaining.splice(pickPromptIndex(remaining, profile, random), 1)[0]);
  }
  return picked;
}
