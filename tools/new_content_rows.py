"""New prompts for the groups the sheet was missing.

Row = (type, category, level, tier, text, emoji, groups)
groups is a comma list of: boys girls lesbians gays couples families coworkers
(identity groups say who it is written for, topic groups say which situation it needs).
Family rows at unhinged stay with step-family, in-laws and distant relatives.
"""


def q(level, groups, rows, category='spicy'):
    return [('question', category, level, '', text, emoji, groups) for text, emoji in rows]


def d(level, groups, rows, tier=''):
    return [('dare', '', level, tier, text, emoji, groups) for text, emoji in rows]


NEW_ROWS = [
    # ---------------------------------------------------------------- boys
    *q('cheeky', 'boys', [
        ('told a story at the pub so many times that I started believing the exaggerated version.', '🍻'),
        ('ordered a light meal after the gym and then finished everyone else\'s chips.', '🍟'),
        ('lost an argument about football and kept bringing it up for a month.', '⚽'),
        ('pretended to know how to fix something while a mate watched me make it worse.', '🔧'),
        ('sent a "be there in five" text while still in the shower.', '🚿'),
    ]),
    *q('spicy', 'boys', [
        ('sent a message about a girl to the group chat that I definitely didn\'t want her to see.', '📱'),
        ('lied about my number to keep up with the lads.', '🤥'),
        ('stayed in the friend zone for six months and called it patience.', '⏳'),
        ('wingmanned so hard that my mate went home with the person I liked.', '🦅'),
        ('got chatted up and spent the whole night wondering if my mates had seen.', '👀'),
    ]),
    *q('unhinged', 'boys', [
        ('gone to a strip club on a stag do and tipped more than I earned that day.', '💸'),
        ('had a lap dance and made small talk about the weather the whole time.', '🌦️'),
        ('sent a nude to the wrong person and said it was a joke.', '🍆'),
        ('pulled a mate\'s ex and waited weeks to tell him.', '🤫'),
        ('watched porn with a mate on a dare and neither of us made eye contact afterwards.', '🎬'),
    ]),
    *q('', 'boys', [('woken up on a mate\'s sofa with no memory of how I got there.', '🛋️')], category='party'),

    # --------------------------------------------------------------- girls
    *q('cheeky', 'girls', [
        ('spent an hour getting ready and then stayed in all night.', '💄'),
        ('taken forty photos to post one and still hated it.', '🤳'),
        ('cried at an advert and blamed my hormones.', '😭'),
        ('screenshotted a text and sent it to the group chat for a second opinion.', '📲'),
        ('borrowed a friend\'s top and forgot to give it back.', '👚'),
    ]),
    *q('spicy', 'girls', [
        ('analysed a guy\'s text with the girls for longer than we actually dated.', '🕵️'),
        ('stalked a date\'s ex so far back that I nearly liked a photo.', '🔍'),
        ('faked a phone call to escape a bad date.', '📞'),
        ('pretended to like a guy\'s favourite band to keep the date going.', '🎸'),
        ('cried in a club toilet and been adopted by strangers who became my best friends for the night.', '🚽'),
    ]),
    *q('unhinged', 'girls', [
        ('bought a vibrator and given it a name.', '💜'),
        ('faked it to be polite and then felt guilty about it.', '🎭'),
        ('left a hookup\'s place before sunrise carrying my shoes.', '👠'),
        ('slept with someone to get over someone else and told the girls everything at brunch.', '🥂'),
        ('sent a dirty text to the group chat instead of to the guy.', '🙈'),
    ]),
    *q('', 'girls', [('danced on a table at a hen do and been told to get down by the manager.', '👰')], category='party'),

    # ------------------------------------------------------------ lesbians
    *q('cheeky', 'lesbians', [
        ('gone from "nice to meet you" to talking about moving in within one conversation.', '🚚'),
        ('owned more flannel than I can count and still bought another one.', '🧥'),
        ('spent a whole night at a bar working out if someone was flirting or just being friendly.', '🍸'),
        ('found out the person I fancied was a friend\'s ex through three mutual friends.', '🕸️'),
        ('added someone online and found twelve mutual friends and one ex in common.', '👭'),
    ]),
    *q('spicy', 'lesbians', [
        ('dated someone who was friends with all my exes.', '💔'),
        ('had a situationship that lasted longer than my last real relationship.', '⏰'),
        ('been in the same group chat as an ex and a current crush at the same time.', '💬'),
        ('overanalysed whether a "hey" at midnight counted as a signal.', '🌙'),
        ('fallen for a straight friend and told nobody but the cat.', '🐈'),
    ]),
    *q('unhinged', 'lesbians', [
        ('had a hookup end with someone asking where my strap-on was.', '🍑'),
        ('been woken up by a lover who decided it was the perfect time for round two.', '⏱️'),
        ('scissored somewhere I definitely shouldn\'t have.', '✂️'),
        ('slept with my ex\'s friend and told the whole group chat before she could.', '📢'),
        ('had a threesome with a couple and felt like the third wheel for ten minutes.', '🎡'),
    ]),
    *q('', 'lesbians,gays', [('danced with a stranger at a Pride party and swapped numbers on the spot.', '🏳️‍🌈')], category='party'),

    # ---------------------------------------------------------------- gays
    *q('cheeky', 'gays', [
        ('turned a coffee run into a full outfit change.', '👔'),
        ('cried at a drag show and called it allergies.', '👑'),
        ('screamed the lyrics to a pop banger in the car with the windows up.', '🎤'),
        ('rated an outfit out of ten in my head and said nothing, loudly.', '💅'),
        ('spent a whole brunch analysing one vague text message.', '🥂'),
    ]),
    *q('spicy', 'gays', [
        ('swiped on a dating app and recognised half the profiles from my friend group.', '📱'),
        ('answered an ex\'s 2am text with "new phone, who dis".', '🌙'),
        ('been on a date and found out three people at the bar had already dated him.', '🍸'),
        ('ghosted someone and matched with them again six months later.', '👻'),
        ('called it wingmanning when I really wanted my friend\'s crush for myself.', '🦅'),
    ]),
    *q('unhinged', 'gays', [
        ('gone to a sauna and stayed more for the playlist than the people.', '🎶'),
        ('been in a darkroom and got lost on the way out.', '🔦'),
        ('sent a nude to someone who screenshotted it for the group chat.', '📸'),
        ('hooked up with a friend\'s ex and kept it secret for a year.', '🤐'),
        ('downloaded a hookup app on the plane and had a date lined up before landing.', '✈️'),
    ]),

    # ------------------------------------------------------------- couples
    *q('cheeky', 'couples', [
        ('pretended to like my partner\'s favourite show to get through the weekend.', '📺'),
        ('stolen the covers all night and denied it in the morning.', '🛏️'),
        ('forgotten an anniversary and covered it with a last-minute reservation.', '🍽️'),
        ('said "I\'m fine" to my partner when I clearly wasn\'t.', '😶'),
        ('sent my partner a meme and waited for a reply that never came.', '🤳'),
    ]),
    *q('spicy', 'couples', [
        ('looked through my partner\'s phone while they were in the shower.', '📱'),
        ('pretended to be asleep to avoid a conversation with my partner.', '😴'),
        ('lied about where I was to plan a surprise and got caught.', '🎁'),
        ('had a fight about something stupid and let it run for three days.', '🥶'),
        ('searched my partner\'s ex online just to check.', '🔎'),
    ]),
    *q('unhinged', 'couples', [
        ('had sex in my partner\'s family home while everyone was downstairs.', '🤫'),
        ('been caught by my partner doing something I shouldn\'t and talked my way out of it.', '🕵️'),
        ('kissed someone else while in a relationship and kept it secret.', '💋'),
        ('slept with someone else during a break and called it a break.', '⏸️'),
        ('sent a nude to someone who wasn\'t my partner.', '📸'),
        ('faked it with my partner so I could go to sleep.', '🎭'),
    ]),
    *q('', 'couples', [
        ('written my partner a love letter and hidden it where they would find it later.', '💌'),
        ('cooked a full dinner for my partner just because.', '🍝'),
    ], category='wholesome'),
    *q('', 'couples', [('left a party early with my partner and told everyone it was food poisoning.', '🤢')], category='party'),

    # ------------------------------------------------------------ families
    *q('cheeky', 'families', [
        ('forgotten to take the kids to school and done a mad dash at ten to nine.', '🏫'),
        ('hidden snacks from my kids so I wouldn\'t have to share.', '🍫'),
        ('hidden in the bathroom to get five minutes of peace from my family.', '🚪'),
        ('claimed a family recipe that I actually bought from a shop.', '🍲'),
        ('told the kids it was a special treat when it was just leftovers.', '🍽️'),
        ('worn my parents\' old clothes and called it vintage.', '🧥'),
    ]),
    *q('spicy', 'families', [
        ('sneaked in past my parents after curfew as an adult.', '🚪'),
        ('told my parents I was at a friend\'s when I was somewhere else entirely.', '🤥'),
        ('missed a family event by faking an illness.', '🤒'),
        ('had a screaming argument at a family dinner and carried on eating.', '🍗'),
        ('told my kids a pet had moved to a farm.', '🐹'),
        ('borrowed money from a sibling and avoided them for months.', '💸'),
    ]),
    *q('unhinged', 'families', [
        ('hooked up with a step-sibling and kept it secret until the wedding.', '🤫'),
        ('had a crush on my brother-in-law or sister-in-law and never said a word.', '😳'),
        ('been caught kissing someone at a family event who I definitely shouldn\'t have been.', '💋'),
        ('flirted with a friend\'s mum or dad and nearly took it further.', '🔥'),
        ('had an affair with a family friend and nobody ever found out.', '🕵️'),
        ('slept with my sibling\'s ex and swore the ex to secrecy.', '🤐'),
        ('hooked up with a cousin\'s friend at a family wedding.', '💒'),
        ('had a one-night stand and found out afterwards they were related to my in-laws.', '😱'),
        ('had sex in my parents\' house while they were in the next room.', '🏠'),
        ('cheated on a partner and told my family a very different story.', '🎭'),
    ]),
    *q('', 'families', [
        ('cooked my grandparents\' recipe and finally got it exactly right.', '👵'),
        ('read a bedtime story to a kid and fallen asleep before they did.', '📖'),
        ('cried happy tears at a family reunion.', '🥹'),
    ], category='wholesome'),
    *q('', 'families', [
        ('been embarrassed by my parents at a restaurant in front of a date.', '🙈'),
        ('introduced a new partner to the family and watched the whole table share baby photos.', '👶'),
    ], category='cringe'),

    # ----------------------------------------------------------- coworkers
    *q('cheeky', 'coworkers', [
        ('thought I was on mute during a meeting and said something I shouldn\'t have.', '🎙️'),
        ('sent a message about my boss to the wrong person.', '📨'),
        ('reheated fish in the office microwave and blamed someone else.', '🐟'),
        ('answered my boss\'s call while pretending to be somewhere else.', '📞'),
        ('hidden in the toilets to avoid a coworker and scrolled for twenty minutes.', '🚽'),
        ('written "per my last email" with way too much rage.', '📧'),
    ]),
    *q('spicy', 'coworkers', [
        ('told my boss I was sick and went to the beach instead.', '🏖️'),
        ('complained about my boss in a group chat and then accidentally added them.', '😬'),
        ('imagined telling my boss exactly what I think of them.', '🗣️'),
        ('counted down the minutes to the end of the workday because of my boss.', '⏰'),
        ('taken credit for a coworker\'s idea and felt guilty for a week.', '💡'),
        ('ended up at the pub with my boss and said far too much.', '🍺'),
    ]),
    *q('unhinged', 'coworkers', [
        ('slept with my boss and told no one.', '🤫'),
        ('had sex at the office and nearly been caught by the cleaner.', '🧹'),
        ('hooked up with a coworker at the Christmas party and avoided them until summer.', '🎄'),
        ('sent a dirty message to the work group chat instead of my lover.', '💬'),
        ('slept with my boss and then asked for a raise.', '💰'),
        ('been caught kissing a coworker in the stationery cupboard.', '🗄️'),
        ('had an affair with a married coworker and watched them at the Christmas party with their partner.', '🥂'),
        ('hooked up with someone from HR and then needed HR.', '📋'),
    ]),
    *q('', 'coworkers', [
        ('brought a coworker coffee on their worst day.', '☕'),
        ('helped a new coworker find their feet on their first day.', '🤝'),
    ], category='wholesome'),
    *q('', 'coworkers', [
        ('called my boss "mum" or "dad" by accident.', '😳'),
        ('replied all by mistake.', '📧'),
    ], category='cringe'),

    # --------------------------------------------------------------- dares
    # cheeky (vanilla)
    *d('cheeky', 'boys', [('Arm wrestle the person next to you, and the loser does ten press-ups.', '💪')]),
    *d('cheeky', 'girls', [('Give the person on your right a compliment worthy of a wedding speech.', '💐')]),
    *d('cheeky', 'gays,lesbians', [('Do your best pop-diva entrance into the room and hold the pose for five seconds.', '🎤')]),
    *d('cheeky', 'families', [('Call a family member and tell them you love them in a cheesy voice.', '📞')]),
    *d('cheeky', 'coworkers', [('Read your last work email out loud in a dramatic movie-trailer voice.', '🎬')]),
    *d('cheeky', 'couples', [('Tell the group one annoying thing your partner does and one thing you love.', '💞')]),
    # spicy
    *d('spicy', 'boys', [('Show the group the last photo you sent to the lads\' chat.', '📱')]),
    *d('spicy', 'girls', [('Show the last selfie in your camera roll and tell the story behind it.', '🤳')]),
    *d('spicy', 'lesbians', [('Give your best U-Haul pitch to the person on your left.', '🚚')]),
    *d('spicy', 'gays', [('Do your best runway walk and let the group score you out of ten.', '💃')]),
    *d('spicy', 'couples', [('Text your partner the first thing that comes to mind, no editing allowed.', '💬')]),
    *d('spicy', 'families', [('Text a family member an embarrassing childhood memory.', '👶')]),
    *d('spicy', 'coworkers', [('Describe your boss using only three words.', '🧑‍💼')]),
    # unhinged, sexual tier
    *d('unhinged', 'boys,gays', [('Tell the group the most embarrassing thing that has ever happened to you in bed.', '🙈')], 'sexual'),
    *d('unhinged', 'girls,lesbians', [('Describe your best ever hookup in exactly three sentences.', '🔥')], 'sexual'),
    *d('unhinged', 'couples', [('Kiss your partner like nobody is watching for fifteen seconds.', '💋')], 'sexual'),
    *d('unhinged', 'coworkers', [('Confess who in the office you would hook up with if there were no consequences.', '🤫')], 'sexual'),
    # unhinged, chaotic tier
    *d('unhinged', 'boys', [('Do a shot and ten press-ups at the same time. Failing counts as another shot.', '🥃')], 'chaotic'),
    *d('unhinged', 'girls', [('Swap an item of clothing with someone in the room until the next round.', '👗')], 'chaotic'),
    *d('unhinged', 'gays,lesbians', [('Send the last person you matched with a pick-up line, with no edits.', '💘')], 'chaotic'),
    *d('unhinged', 'couples', [('Let your partner scroll through your camera roll for twenty seconds.', '📸')], 'chaotic'),
    *d('unhinged', 'families', [('Call a relative and ask them for advice on a made-up problem for thirty seconds.', '☎️')], 'chaotic'),
    *d('unhinged', 'coworkers', [('Open your work chat and read the most recent message out loud.', '💼')], 'chaotic'),
    # unhinged, safe tier
    *d('unhinged', 'couples', [('Tell the group how you and your partner met, with all the awkward details.', '💑')], 'safe'),
    *d('unhinged', 'families', [('Tell the group your favourite family memory.', '🏡')], 'safe'),
    *d('unhinged', 'coworkers', [('Tell us the funniest thing a coworker has ever said.', '😂')], 'safe'),
]
