# Outlets — sourcing policy for this edition

How the desk decides what counts as a source, how confirmation is
tallied, and what happens when the record is corrected.

## The outlets the desk used

The desk worked from the wires and the big newsrooms, because they are
the ones that report the same event independently on the same day.

**Wires and agencies:** AP News, Reuters. These two are the backbone of
the confirmation count: a story both of them carry is confirmed before
anything else is asked.

**International broadcasters:** BBC News, DW, Al Jazeera. The BBC is
the desk's first check for a British angle and for tolls; DW for
continental Europe; Al Jazeera for the Gulf, the Levant and Gaza.

**Newspapers:** The Guardian, The Times, South China Morning Post,
Liberty Times, Ming Pao. The Guardian for British and American politics;
The Times for the Premier League round; the SCMP for China and Hong
Kong; the Liberty Times for Taiwan; Ming Pao for the Doha forum.

**Specialist sources:** Formula1.com and the motorsport wires for the
Grand Prix; CCTV and Xinhua as the primary sources for the Fujian
tunnel fire, always paired with a Western outlet before the toll is
trusted; PBS for the San Antonio shooting; the Wall Street Journal for
the friendly-fire inquiry; The Verge for the cryptography finding;
Bloomberg for the Nvidia filing; Sky News for the MI6 speech; Al
Arabiya and regional wires for the Farasan strike.

## How confirmation is counted

- **CONFIRMED** means two or more distinct outlets carried the story
  with matching core facts on 5 or 6 December. A wire and a newspaper
  that both quote the same agency release do not count as two: the desk
  looked for two independent reports, not two copies of one.
- **OFFICIAL** means the fact comes from a statement on the record: a
  government announcement, a company's own filing, a speech, or a
  court filing. One outlet carrying it is enough for the label, because
  the source is the statement itself, not the outlet's reporting.
- **REPORTED** means one wire or local source carried it and the desk
  could not find a second independent account before the build. The
  panel says what the source said and no more.
- **CLAIM** means one side's claim, presented as a claim. No story on
  this page carries the CLAIM label: the closest candidate, the Houthi
  account of the Farasan strike, is carried as REPORTED because the
  strike itself was confirmed by the coalition's response.

## Wires against newspapers

A wire is fast and spare; a newspaper is slower and fuller. The desk
uses the wire to confirm that an event happened and the newspaper to
confirm the details around it. When the two disagree on a number — as
they did on the Pakistan mine toll, first nine, then eight — the desk
waits for the later, confirmed figure and uses that, and notes the
change in SOURCES.md.

State media is treated as a primary source for the event it reports
(CCTV and Xinhua for the tunnel fire) and never as the sole source for
a toll. The toll of 26 was trusted only once the BBC and AP carried the
same figure from the same state reports.

## What does not count

- Aggregators that reprint a wire without adding reporting. They are
  useful for finding a story and useless for confirming it.
- Social media posts, even from the people involved, unless a newsroom
  has verified them.
- A single outlet's exclusive, however reputable, unless the label is
  REPORTED and the panel attributes it. The China space test and the
  friendly-fire inquiry are both carried that way.
- Anything first reported before 6 December in every time zone. That is
  the DATE CHECK rule, and it is applied before the confirmation rule,
  not after: a well-confirmed story from 4 December is still out.

## Corrections

When the desk gets a fact wrong, the correction goes into SOURCES.md
first, then onto the page in the next build. Two corrections were made
during this build, both before the commit:

1. Story 25 (Bolsonaro) was downgraded from CONFIRMED to REPORTED,
   because only one wire's account was in hand.
2. Story 2's pin was moved from the middle of the Strait of Hormuz to
   Bandar Abbas, the nearest port on the Iranian coast.

No correction has been needed since. If a reader finds an error, the
desk's address is the repository itself: open an issue there and the
correction will be logged here first.

## Outlet profiles

**AP News.** The American wire, and the desk's first check for any
story. Its reports are spare and fast, and its tolls are the ones the
desk trusts first. It confirmed the Fort Hood execution, the F-16 loss
and the tunnel fire.

**Reuters.** The British wire, and the desk's second check. Its
exclusives — the China satellite test, the friendly-fire inquiry's
rival — are carried as REPORTED until a second source appears. It
confirmed the Waltz appointment, the MI6 speech and the Abu Dhabi pole.

**BBC News.** The British broadcaster, and the desk's first check for
a British angle and for tolls. Its live coverage led with the Fort Hood
execution at 00:30 UTC. It confirmed the tunnel fire's toll and the
Pakistan mine toll.

**Al Jazeera.** The Doha broadcaster, and the desk's first check for
the Gulf, the Levant and Gaza. It confirmed the Fort Hood execution,
the Pakistan mine attack and the Hezbollah announcement.

**DW.** The German broadcaster, and the desk's check for continental
Europe. It confirmed the F-16 loss, the Waltz appointment and the
Pakistan mine attack.

**The Guardian.** The British newspaper, and the desk's check for
British and American politics. It confirmed the Fort Hood execution.

**The Times.** The British newspaper, and the desk's check for the
Premier League round. It confirmed the United win and the rest of the
round.

**South China Morning Post.** The Hong Kong newspaper, and the desk's
check for China and Hong Kong. It confirmed the tunnel fire and the
Pakistan mine attack.

**Liberty Times.** The Taiwanese newspaper, and the desk's check for
Taiwan. It is the source for the premier's 11th refusal.

**Ming Pao.** The Hong Kong newspaper, and the desk's check for the
Doha forum. It carried the UN chief's Hormuz formula.

**Formula1.com.** The sport's own site, and the desk's check for the
Grand Prix. It carried the official qualifying classification: Hadjar
1:23.956, Antonelli second by 0.117 seconds.

**PBS.** The American public broadcaster, and the desk's check for the
San Antonio shooting. Its account is the single source for that brief.

**The Verge.** The technology site, and the desk's check for the AI
labs' finding. It carried the joint statement from OpenAI and
Anthropic.

**Bloomberg.** The financial wire, and the desk's check for the Nvidia
filing. It carried the company's disclosure and the market's reaction.

**Sky News.** The British broadcaster, and the desk's check for the
MI6 speech. It carried the disinformation warning as its lead.

**CCTV and Xinhua.** China's state broadcaster and state news agency.
They are the primary sources for the tunnel fire, and never the sole
source for a toll: the toll of 26 was trusted only once the BBC and AP
carried the same figure.

