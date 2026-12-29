"""
Idempotent seeder for approved original HudIsThinking philosophy essays
(separate from seed_verbatim_articles.py so legacy verbatim imports remain untouched).
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from philosophy.models import Argument, PhilosophyCategory, PhilosophyTag


ESSAY_SLUG = 'divine-hiddenness-why-is-everything-spiritual-hidden'
ESSAY_TITLE = (
    'The Problem of Divine Hiddenness: Why Classical Critiques Miss the Hiddenness '
    'of the Spiritual World'
)
ESSAY_THESIS = (
    "Even as an atheist, I think J. L. Schellenberg's divine hiddenness premise misses the mark. "
    "Conceding that God Himself may have coherent reasons to remain hidden exposes a sharper puzzle: "
    "why does the entire spiritual world God supposedly created remain hidden too?"
)

ESSAY_CONTENT = """For centuries, philosophers and theologians have wrestled with the apparent silence of God. In contemporary analytic philosophy, that silence has been turned into one of the most influential deductive arguments for atheism: the **argument from divine hiddenness**.

Even as someone who doesn't believe in God, I don't think the standard formulation targets the strongest pressure point. Conceding that God Himself may have coherent reasons to remain hidden doesn't end the inquiry — it exposes a sharper puzzle about the rest of the spiritual world:

> *"I don't really think that the argument is so strong, so much as I think the question that's raised is an important question, right? I think the better question would be: why is the degree to which God is hidden so great? ... And I think an even better question is: although God might have some motives or some sort of requirements for being hidden, I think a more interesting question is: why is the spiritual world that was brought into reality by God ... like demons, jinn, angels, etc. — why are they so hidden?"*

## A Quick Look at Where the Argument Came From

Historically, divine hiddenness wasn't treated as a proof for atheism. In **Isaiah 45:15** (*"Truly, you are a God who hides himself"* — the root of the Latin phrase ***deus absconditus***), God's silence is a source of lament and mystery, not unbelief. Early modern and existential thinkers flipped it into a feature of faith: **Blaise Pascal** argued God leaves *"enough light"* for seekers and *"enough obscurity"* for the indifferent, and **Søren Kierkegaard** insisted God stays *incognito* because unmistakable proof would overwhelm genuine faith and agency.

Canadian philosopher **J. L. Schellenberg** — who studied at Oxford under Richard Swinburne — turned that old theological theme into a formal argument against the existence of God. In *Divine Hiddenness and Human Reason* (Cornell University Press, 1993, p. 83), his original formulation runs:

1. **If there is a God, he is perfectly loving.**
2. **If a perfectly loving God exists, reasonable non-belief does not occur.**
3. **Reasonable non-belief occurs.**
4. *(Therefore, no perfectly loving God exists; consequently, God does not exist.)*

In *The Hiddenness Argument* (Oxford University Press, 2015, ch. 4), Schellenberg refined this around **nonresistant nonbelief** — the absence of belief *not* caused by a person's resistance to a relationship with God. To be fair to him, he draws a careful distinction between **(1)** believing God exists, **(2)** choosing to enter a relationship with God, and **(3)** choosing to obey or love God. His claim is about the *availability* of a relationship, not forced participation in one.

## Challenging Premise 2: Understanding Respect vs. Authoritative Pressure

In my response to Schellenberg's original formulation, I focus directly on **Premise 2** — questioning whether perfect love truly rules out reasonable nonbelief:

> *"First of all, an act of perfect love is not merely a simple thing. I would take love to be conceptual, but I think there's a set of things associated with love that can clearly demonstrate love. One of the things about love — in particular when it comes to a loving God not just having some sort of property or trait of love, but exhibiting love and having a relation of love, because love in this directed way typically involves some sort of reciprocation, but even if it didn't — I think love involves a certain level of understanding and respect. Not so much respect to a fault, not an authoritative respect, but an understanding respect."*

> *"So I think if God had an understanding respect for his own creation, it would be perfectly reasonable to conclude that God in his power would have very, very good reasons for both loving a person and having reasonable non-belief occur."*

### Where I Depart From Richard Swinburne’s Free-Will Reply

Oxford philosopher **Richard Swinburne** — Schellenberg’s former teacher — famously argues in *The Existence of God* (2nd ed., 2004, ch. 11) that *"In order to give us greater freedom, he has good reason to remain ‘hidden’ for a limited time."* Swinburne frames hiddenness primarily around preserving moral freedom so humans can authentically choose their own character and response to God.

I agree with Swinburne that hiddenness and love are compatible, but I take a different angle — focusing on **meaning, reverence, and relational pressure** rather than free will alone:

> *"I think the freedom that he's in reference to is the ability to not only find him on your own, seek him on your own, but also have your own reasons to find. For example, imagine an explorer who dedicated his entire life to finding a treasure. How much more meaningful will it be, and how much more will it make his life, and how much more will he consider the treasure when he finally finds it? Versus if it's obvious to somebody that there's treasure on the way home, and he just decides to not get it, not get it, and finally one day on the way home he decides, 'Yeah, sure, I'll grab that.' Think about the distinction between the personal meaning between the two treasures."*

> *"Now, you could commonly say that God has some sort of duty or obligation to do so, but I would be careful in that because the only duty and obligation God has is to be consistent with his character. So the only thing that would need to be established is that lovingness and reasonable non-belief occurring are mutually compatible. And I would argue they're very much mutually compatible."*

### Authority, Reverence, and Non-Coercive Relationship

Even setting aside abstract definitions of freedom, two human analogies show why unmistakable divine authority can distort the quality of a relationship — starting with parenting:

> *"I think a good father would not force the person to respect him or force the person to know that he is an authority figure, but I think a good father would show that they're a good authority figure, and also be able to provide a good enough example so that the son on his own terms can experience things of the world, come to his own decision, and eventually be like, 'Yeah, I understand the authority my dad has, I understand that the things he said is right.' Obviously that's humanizing an element of God, but I do not believe that loving God and reasonable non-belief occurring are two contradictory things. I think the motivation is very much there, and I think the motivation is very much valid."*

> *"Sometimes the best way to know that someone really believes, really cares, is by creating an environment with the least amount of coercion."*

A second analogy highlights the power-imbalance problem even more sharply — directly engaging Schellenberg’s distinction between *knowing* God exists and *choosing* a relationship:

> *"Let's say that in a workplace you have an assistant and you're the assistant's boss, and let's say you're interested in this assistant romantically. I'm sure the average person would think that that authoritative role — forced interactions all the time, they come into your office all the time, they answer to you all the time — I think people would question whether or not, if the person seemed like they were reciprocating the feelings, that reciprocation is true, is genuine, is coerced, whether or not they're doing it to preserve their job. And in the same way, I find it no different with God. Why would God in his authoritative position — which would be way more than a boss, by the way — the fact of knowing him would basically force you into a dilemma where if God is real, then there are some entailments with that, especially if it's a Christian God: if the Christian God is real, the Bible must be real, there must be some form of heaven and hell, the consequences would be made exactly known. And even if he had zero love, zero desire, zero purpose, pragmatically or prudentially, you could still just say 'I accept God on those terms,' which I don't think is the aim of God whatsoever."*

> *"And in that way, I disagree here with J.L. Schellenberg, even though I am an atheist. I do disagree that these things are mutually exclusive — this idea that a loving God and other beings within the domain he created, despite him wanting a good relationship, for non-belief to occur. I disagree with his notions."*

> *"In the case of Richard Swinburne, I tend to disagree that free will really answers this. I think it's a mixture of the authoritative and reverential role that God has in the average person, the importance of that respect and reverence, and also the meaning behind the relation. It's not necessarily strictly for the preservation of free will. I don't think free will alone gets you that. In the example of the boss and the assistant, the assistant could very much still have free will even if there's an authoritative relationship, to speak her mind, to say certain things. It's just a certain level of pressure. I think it's a combination of the magnitude and greatness of God as he's ascribed by his attributes and properties, and the level of authority that that would have over an individual for knowing that. It's just on a different level than calculable. If a God really was to seek personal relation and not just obligatory relation, I think it would make sense that the God was hidden. I don't think it's necessarily logically required."*

## Michael C. Rea and the Presuppositions Behind "Perfect Love"

A second major critique comes from Notre Dame philosopher **Michael C. Rea**. In his essay *"Hiddenness and Transcendence"* (*Essays in Analytic Theology*, Vol. II, Oxford University Press, 2020, pp. 172–192; adapted from *The Hiddenness of God*, 2018), Rea writes plainly:

> *"This chapter argues that the Schellenberg problem is an attack on a straw deity."*

Rea’s contention is that Schellenberg relies on contestable, heavily human-centered assumptions about what divine love must look like — assumptions major historical theologians would reject in light of divine transcendence. I see a similar flaw in how people instinctively picture a "loving" agent:

> *"I tend to align with Michael here, because in his essay Hiddenness and Transcendence, he directly says, 'This chapter argues that the Schellenberg problem is an attack on a straw deity.' And I think he's correct because Schellenberg does rely on particular assumptions about what divine love must entail. And that presupposition is why his argument might seem strong to him and to other people by their idea of love."*

> *"People might look at it like a judge. For example, a judge could still be perfectly loving and give someone the maximum sentence. You might say that a loving judge would be as forgiving and as graceful as humanly possible, but it's going to depend on the goals, the means, the personality, reasonability, all these different things. So someone who comes in trying to judge a judge — and although that's funny language — someone who comes to say, 'If you were really all-loving, then you would be maximally graceful, or you would never give maximum punishment,' seems to misunderstand the actual parameters, goals, and aims of the judge itself."*

*(A fair counter-question worth keeping open for debate: if divine transcendence removes ordinary expectations of loving behavior, how much predictive content remains in calling God "perfectly loving"?)*

## Flipping the Question: If God Is Hidden, Why Is the Entire Spiritual World Hidden?

Rejecting Schellenberg’s deductive conclusion doesn't mean divine hiddenness stops being interesting. Once God’s own possible motives for personal hiddenness are granted, two sharper questions come into focus — one about the *degree* of hiddenness, and another about everything else classical theism places inside the created world:

> *"I think the better question would be: why is the degree to which God is hidden so great? Why is typically a book, or someone who's read the book, required for the revelation of God typically, or the revelation of a specific God in the case of the Christian God? I think that's a far better question."*

> *"And I think an even better question is: although God might have some motives or some sort of requirements for being hidden, I think a more interesting question is: why is the spiritual world that was brought into reality by God, or created into reality by God, and the spiritual things like demons, jinn, angels, etc. — why are they so hidden? Why are they hidden to the degree that they're hidden? Because they don't have the same motivations. In fact, angels and demons to a degree have their own free roam on Earth. So I think an even better question would be: why do we not see and observe those things? Why are those things hidden? Because seemingly those things would point to God and still require investigation, and seemingly they're very hidden from either science or empiricism in a meaningful way."*

That final pivot is the starting point of my broader formal essay, **[The Argument from Spiritual Non-Convergence](/philosophy/the-argument-from-spiritual-non-convergence/)**, which grants hiddenness of direct access to God (`P2`) and examines whether indirect, public spiritual phenomena — prayer, healing, miracles, demonic or angelic activity, mystical claims — produce consistent, reliable, observer-independent evidence across investigated domains.

---

### Debate This on Connect

Even if a perfectly loving God has good reasons to stay personally hidden, does that explain why angels, demons, miracles, and other spiritual phenomena appear just as hidden from empirical investigation? [Join the debate on HudIsThinking Connect →](https://connect.hudisthinking.com/)

---

### Note on Quoted First-Person Passages
*All italicized block quotes (aside from the cited scholarly quotations) come directly from my spoken audio response on divine hiddenness (11:18 recording). Only filler words, verbal pauses, stutters, and false starts were removed; the phrasing, analogies, and reasoning are preserved in my own words.*
"""

ESSAY_JUSTIFICATIONS = """### Quick Reference: Other Common Objections to Schellenberg

For readers exploring the wider debate (as catalogued in the *Stanford Encyclopedia of Philosophy*), responses generally fall into six buckets:

| Objection | Core Contention | Premise Challenged |
| :--- | :--- | :--- |
| **Free Will** *(Swinburne)* | Unambiguous disclosure could interfere with meaningful freedom. | P2 |
| **Soul-Making** | Hiddenness creates space for moral or spiritual growth. | P2 |
| **Divine Transcendence** *(Rea)* | Human expectations of loving conduct may not apply straightforwardly to God. | P2 |
| **Skeptical Theism** | God may have morally sufficient reasons beyond human comprehension. | P2 |
| **Implicit Relationship** | Someone may relate to God without explicitly believing God exists. | P3 |
| **Universal Resistance** | All nonbelief traces back to human resistance or sin. | P4 |

### Companion Formal Argument
For the full formal syllogism (`P1–P6`, `C`) extending the final question about hidden spiritual phenomena, see [The Argument from Spiritual Non-Convergence](/philosophy/the-argument-from-spiritual-non-convergence/).
"""

ESSAY_REFERENCES = """- Schellenberg, J. L. (1993). *Divine Hiddenness and Human Reason*, p. 83. Cornell University Press.
- Schellenberg, J. L. (2015). *The Hiddenness Argument: Philosophy's New Challenge to Belief in God*, Ch. 4, pp. 35–51. [Oxford University Press](https://academic.oup.com/book/12756/chapter-abstract/162881112).
- Schellenberg, J. L. (2017). "Divine Hiddenness: Part 1 (Recent Work on the Hiddenness Argument)." *Philosophy Compass*. [PDF](https://www.jlschellenberg.com/uploads/8/5/6/1/8561683/divine_hiddenness--part_1.pdf).
- Swinburne, R. (2004). *The Existence of God*, 2nd ed., Ch. 11. [Oxford University Press](https://academic.oup.com/book/1828/chapter/141540049).
- Rea, M. C. (2020). "Hiddenness and Transcendence." In *Essays in Analytic Theology*, Vol. II, pp. 172–192. [Oxford University Press](https://academic.oup.com/book/31852/chapter-abstract/267494052) (see also *The Hiddenness of God*, 2018).
- Howard-Snyder, D., & Green, A. "Hiddenness of God." [*Stanford Encyclopedia of Philosophy*](https://plato.stanford.edu/entries/divine-hiddenness/).
- Pascal, B. *Pensées* (*deus absconditus*, following Isaiah 45:15).
- Kierkegaard, S. *Philosophical Fragments* & *Concluding Unscientific Postscript*.
"""

CITE_APA = (
    "Amaral, H. J. (2026). The Problem of Divine Hiddenness: Why Classical Critiques Miss the "
    "Hiddenness of the Spiritual World (Version 1.0). HudIsThinking LLC. "
    "https://hudisthinking.com/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden/"
)
CITE_MLA = (
    'Amaral, Hudson J. "The Problem of Divine Hiddenness: Why Classical Critiques Miss the '
    'Hiddenness of the Spiritual World." HudIsThinking, Version 1.0, 28 Dec. 2026, '
    "https://hudisthinking.com/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden/."
)


def seed_essays():
    cat_essays, _ = PhilosophyCategory.objects.get_or_create(
        slug='essays',
        defaults={
            'name': 'Essays',
            'order': 2,
            'description': 'Philosophical essays, commentary, and responses to classical and contemporary arguments.',
        },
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
            'category': cat_essays,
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
