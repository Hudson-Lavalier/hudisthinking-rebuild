"""
Idempotent seeder for new original HudIsThinking philosophy essays
(separate from seed_verbatim_articles.py so legacy verbatim imports remain untouched).
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from philosophy.models import Argument, PhilosophyCategory, PhilosophyTag


ESSAY_SLUG = 'divine-hiddenness-why-is-everything-spiritual-hidden'
ESSAY_TITLE = 'Beyond Divine Hiddenness: If God Stays Hidden, Why Is Everything Spiritual?'
ESSAY_THESIS = (
    "Even as an atheist, I disagree with J. L. Schellenberg's Premise 2 that a perfectly loving God "
    "cannot coexist with reasonable nonbelief. The sharper question isn't why God stays personally "
    "hidden — it's why the entire spiritual realm God supposedly created remains hidden too."
)

ESSAY_CONTENT = """I'm an atheist, and I think the classic **divine hiddenness** argument gets its own strongest question wrong.

Before giving my pushback — and flipping the question on its head — here is the standard formulation of the argument and where the main debate sits.

## Background: J. L. Schellenberg's Argument from Divine Hiddenness

Although divine hiddenness is a much older theological problem, Canadian philosopher **J. L. Schellenberg** gave it its most influential modern deductive form.

### Original Formulation (*Divine Hiddenness and Human Reason*, 1993, p. 83)
1. If there is a God, God is perfectly loving.
2. **If a perfectly loving God exists, reasonable nonbelief does not occur.**
3. Reasonable nonbelief occurs.
4. *(Therefore, no perfectly loving God exists; consequently, God does not exist.)*

### Revised Formulation (*The Hiddenness Argument*, 2015, ch. 4)
Schellenberg later tightened the argument around *nonresistant nonbelief* — the absence of belief not caused by a person's resistance to a relationship with God:

- **P1:** If God exists, God is perfectly loving.
- **P2:** A perfectly loving God would always be open to a personal relationship with every person capable of such a relationship.
- **P3:** Being open to such a relationship entails that nonresistant persons believe that God exists.
- **P4:** Nonresistant nonbelievers exist.
- **C:** Therefore, a perfectly loving God does not exist, and God does not exist.

It's worth being fair to Schellenberg: he isn't claiming God must *force* people into loving or obeying God. He separates three distinct things — **believing God exists**, **choosing to enter a relationship**, and **choosing to love or obey**. Most classical responses still attack one of those premises:

| Objection | Core Contention | Premise Challenged |
| :--- | :--- | :--- |
| **Free Will** *(e.g., Richard Swinburne)* | Unambiguous awareness of God could interfere with meaningful freedom. | P2 |
| **Soul-Making** | Hiddenness creates room for moral or spiritual growth. | P2 |
| **Divine Transcendence** *(e.g., Michael C. Rea)* | Human expectations of loving conduct may not map cleanly onto God. | P2 |
| **Skeptical Theism** | God may have morally sufficient reasons beyond human comprehension. | P2 |
| **Implicit Relationship** | Someone might relate to God without explicitly believing God exists. | P3 |
| **Universal Resistance** | All nonbelief traces back to human resistance or sin. | P4 |

---

## Why I Disagree With Schellenberg's Premise 2

Even as an atheist, I disagree that a perfectly loving God and reasonable nonbelief are mutually exclusive.

An act of perfect love isn't a flat, single-switch property. It involves a whole set of attitudes and practices — especially in a *relational* sense — including **understanding respect**, not just authoritative respect demanding deference.

If God has that kind of understanding respect for human beings, then God could easily have very good reasons for allowing reasonable nonbelief to occur.

In *The Existence of God* (2004, ch. 11), **Richard Swinburne** reaches for free will, writing: *"In order to give us greater freedom, he has good reason to remain 'hidden' for a limited time."* I actually don't think free will alone gets you there. You can still have free will under pressure — what changes is **meaning**, **reverence**, and **coercion**.

A few everyday analogies make that clear:

### 1. The Explorer and the Treasure
Imagine an explorer who spends an entire lifetime searching for a hidden treasure. Compare how meaningful that discovery is to someone who walks past a pile of treasure on their commute home, ignores it for months, and finally says, *"Sure, I'll grab that."* The freedom to pick it up exists in both cases — the personal meaning doesn't.

### 2. The Father and the Son
A good father doesn't force his son to respect him purely through raw authority. He models a good enough example that the son can live, experience the world, make his own judgments, and eventually *recognize* that his father's wisdom held up. Showing goodness earns something forcing compliance never can.

### 3. The Boss and the Assistant
Picture a workplace where a boss is romantically interested in an assistant who reports to them directly and has to interact with them every day. Even if the assistant seems to reciprocate, anyone watching would reasonably wonder: *Is that genuine, or are they just trying to keep their job?*

With God, that power imbalance would be infinitely larger than a boss's. Even if Schellenberg is right that *knowing* God exists doesn't strictly force love, unmistakable awareness of an all-powerful authority — along with heaven, hell, and eternal stakes — still turns belief into **prudential self-preservation**. You wouldn't need to love God to accept God on those terms; the sheer authority would pressure you into it.

## Why "Loving" Doesn't Force One Narrow Behavior

This is also where I line up with **Michael C. Rea**'s critique in *Hiddenness and Transcendence* (2020, pp. 172–192), where he writes: *"This chapter argues that the Schellenberg problem is an attack on a straw deity."* Rea points out that Schellenberg relies on specific assumptions about what divine love must look like that aren't necessarily commitments of traditional theology.

Think of a **judge**. A judge can genuinely care about people and still hand down a maximum sentence. Calling someone "loving" only tells you they aren't malicious; it doesn't automatically dictate what aims, parameters, and moral reasons govern how they act. In the same way, assuming a loving God must eliminate all reasonable nonbelief smuggles in a very specific, human picture of what God's love is required to do.

So while I'm an atheist, I don't think Schellenberg closes the case here.

---

## The Better Question Nobody Asks

That doesn't let classical theism off the hook — it just points at two much sharper questions:

First, even if God has reasons to stay hidden, **why is the degree of hiddenness so extreme?** Why does learning about a specific God so often funnel down to encountering a particular book, or someone who read that book?

Second — and even stronger — **grant God every motive for personal hiddenness.** Maybe God wants genuine, uncoerced relationship instead of obligatory compliance. Fine.

**Then why is the rest of the spiritual world hidden too?**

Under classical theistic worldviews, God didn't just create physical reality and step back. God supposedly populated reality with spiritual beings and spiritual phenomena — angels, demons, jinn, prayer, healing, signs, miracles. Those beings don't share God's authoritative motive for staying hidden. In fact, angels and demons are often described as having their own roam and acting inside the world.

Encountering reliable spiritual phenomena wouldn't coerce anyone into loving God. It would simply be part of observable reality — something people could actually investigate, test, and grapple with. Yet empirically and scientifically, all of it stays strikingly hidden from almost everyone.

If you want the full formal version of that second question — complete with biblical citations and the empirical research across prayer, healing, mysticism, and paranormal claims — read [The Argument from Spiritual Non-Convergence](/philosophy/the-argument-from-spiritual-non-convergence/).

---

### Debate This on Connect

Even if God has good reasons to stay personally hidden, does that explain why spiritual phenomena — angels, demons, miracles, prayer — stay just as hidden from observation? [Push back on Connect →](https://connect.hudisthinking.com/)
"""

ESSAY_REFERENCES = """- Schellenberg, J. L. (1993). *Divine Hiddenness and Human Reason*, p. 83. Cornell University Press.
- Schellenberg, J. L. (2015). *The Hiddenness Argument: Philosophy's New Challenge to Belief in God*, Ch. 4, pp. 35–51. [Oxford University Press](https://academic.oup.com/book/12756/chapter-abstract/162881112).
- Schellenberg, J. L. (2017). "Divine Hiddenness: Part 1 (Recent Work on the Hiddenness Argument)." *Philosophy Compass*. [PDF](https://www.jlschellenberg.com/uploads/8/5/6/1/8561683/divine_hiddenness--part_1.pdf).
- Swinburne, R. (2004). *The Existence of God*, 2nd ed., Ch. 11. [Oxford University Press](https://academic.oup.com/book/1828/chapter/141540049).
- Rea, M. C. (2020). "Hiddenness and Transcendence." In *Essays in Analytic Theology*, Vol. II, pp. 172–192. [Oxford University Press](https://academic.oup.com/book/31852/chapter-abstract/267494052) (see also *The Hiddenness of God*, 2018).
- Howard-Snyder, D., & Green, A. "Hiddenness of God." [*Stanford Encyclopedia of Philosophy*](https://plato.stanford.edu/entries/divine-hiddenness/).
"""

ESSAY_JUSTIFICATIONS = """### Note on Origin & Authorship
The core argument, disagreement with both Schellenberg's Premise 2 and purely free-will-based replies like Swinburne's, all four analogies (explorer/treasure, father/son, boss/assistant, judge), and the flip to hidden spiritual phenomena come directly from Hudson Amaral's spoken monologue — lightly edited for readability and paired with verified background citations.

### Companion Argument
For the formal syllogism (`P1–P6`, `C`) extending the final question about hidden spiritual phenomena, see [The Argument from Spiritual Non-Convergence](/philosophy/the-argument-from-spiritual-non-convergence/).
"""

CITE_APA = (
    "Amaral, H. J. (2026). Beyond Divine Hiddenness: If God Stays Hidden, Why Is Everything Spiritual? "
    "(Version 1.0). HudIsThinking LLC. "
    "https://hudisthinking.com/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden/"
)
CITE_MLA = (
    'Amaral, Hudson J. "Beyond Divine Hiddenness: If God Stays Hidden, Why Is Everything Spiritual?" '
    "HudIsThinking, Version 1.0, 28 Dec. 2026, "
    "https://hudisthinking.com/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden/."
)


def seed_essays():
    cat_args, _ = PhilosophyCategory.objects.get_or_create(
        slug='arguments',
        defaults={'name': 'Arguments', 'order': 1, 'description': 'Formal philosophical arguments and treatises.'},
    )
    tag_theology, _ = PhilosophyTag.objects.get_or_create(
        slug='philosophy-of-religion',
        defaults={'name': 'Philosophy of Religion'},
    )
    tag_epist, _ = PhilosophyTag.objects.get_or_create(
        slug='epistemology',
        defaults={'name': 'Epistemology'},
    )
    tag_freewill, _ = PhilosophyTag.objects.get_or_create(
        slug='free-will',
        defaults={'name': 'Free Will'},
    )

    arg, created = Argument.objects.update_or_create(
        slug=ESSAY_SLUG,
        defaults={
            'title': ESSAY_TITLE,
            'category': cat_args,
            'published_date': '2026-12-28',
            'thesis': ESSAY_THESIS,
            'content': ESSAY_CONTENT.strip(),
            'justifications': ESSAY_JUSTIFICATIONS.strip(),
            'references': ESSAY_REFERENCES.strip(),
            'citation_apa': CITE_APA,
            'citation_mla': CITE_MLA,
            'is_published': True,
        },
    )
    arg.tags.set([tag_theology, tag_epist, tag_freewill])
    print(f"Seeded essay: {arg.title} (Created={created}, Len={len(arg.content)})")


if __name__ == '__main__':
    seed_essays()
