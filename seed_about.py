"""
Idempotent About page seeder for HudIsThinkingSite.

Ensures every fresh Cloud Run container boots with Hudson Amaral's real,
human-written About page instead of the single-line Django placeholder.
Preserves custom edits made in Django Admin if the content no longer matches
the legacy placeholder.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import AboutPage

ABOUT_TITLE = "About Hudson Amaral & HudIsThinking"
ABOUT_META_DESCRIPTION = (
    "I'm Hudson Amaral — independent philosophical writer, software and game developer, "
    "and founder of HudIsThinking LLC."
)

ABOUT_CONTENT = """I'm **Hudson Amaral** — an independent philosophical writer, software and game developer, and the person behind **HudIsThinking LLC**.

I'm not an academic philosopher, and I'm not trying to pretend I hold institutional credentials. HudIsThinking is where I put the work I actually care about: formal philosophical arguments, software and indie games, structured debate tooling, and fiction.

## How I Got Here

My path into philosophy started inside religion, not outside it. I spent years deeply invested in Christianity — including roughly two years leading Bible studies — taking the questions seriously and pushing hard on what those claims actually entail. Over time, that inquiry led me to atheism, and from there into broader philosophy: ethics, epistemology, metaphysics, and how anyone builds a coherent worldview without leaning on easy answers.

That background is still why philosophy matters to me. I'm less interested in winning rhetorical points than in testing whether an idea holds up when you actually follow its premises all the way through.

## Where I Stand Philosophically

My positions are active working views, not fixed dogma:

- **Metaethics:** Moral constructivism and constitutivism.
- **Epistemology:** Pragmatism and conceptualism.
- **Metaphysics:** Naturalism.
- **Existential Philosophy:** Meaning, purpose, and human agency.
- **Philosophy of Religion:** Divine command theory, the problem of suffering, and theological coherence.

## What I'm Working On

- **Normative Ethics & Agency:** Developing an ethical framework grounded in the constitutive conditions of rational agency, alongside the moral significance of consciousness and logic — engaging thinkers like **Alan Gewirth** and **Christine Korsgaard**.
- **Formal Essays & Arguments:** Publishing structured, cited arguments on [Philosophy](/philosophy/) under `CC BY-ND 4.0` so anyone can read, challenge, and cite them intact.
- **HudIsThinking Connect:** Building [Connect](https://connect.hudisthinking.com/) as a dedicated space for essays, discussion rooms, and moderated live debates across philosophical fields.
- **Games, Software & Fiction:** Building independent games and tools (including a philosophy-inspired deckbuilder, [Terminal Trader](/projects/terminal-trader-game/), [Polygambit](/projects/polygambit/), and [H.U.D.](/projects/hud/)) and writing my novel [Enmity](/projects/enmity/). I also bring a day-to-day background in SEO, digital marketing, and technology — mostly because I like turning abstract ideas into things people can actually navigate, play, and test.

## What I Value

- **Intellectual honesty** — saying what an argument actually shows, including where it might break.
- **Logical consistency and coherence** — holding my own views to the same standard I apply to everyone else's.
- **Good-faith discourse** — steelmanning disagreements instead of flattening them.
- **Willingness to revise** — changing my mind when a better argument shows up.
- **Respect for conscious beings and individual agency** — the baseline behind most of the ethics I care about.

---

### Get in Touch

Want to push back on an argument, talk about a project, or ask about access to a game or tool? Email me at [support@hudisthinking.com](mailto:support@hudisthinking.com), or jump into a debate on [HudIsThinking Connect](https://connect.hudisthinking.com/).
"""


def seed_about():
    about_obj = AboutPage.get_solo()
    is_placeholder = (
        not about_obj.content.strip()
        or '[Content placeholder' in about_obj.content
        or about_obj.content.strip() == (
            "Personal archive of philosophical arguments, written manuscripts, and software works."
        )
    )
    if is_placeholder:
        about_obj.title = ABOUT_TITLE
        about_obj.content = ABOUT_CONTENT.strip()
        about_obj.meta_description = ABOUT_META_DESCRIPTION
        about_obj.save()
        print(f"Seeded About page: {about_obj.title} ({len(about_obj.content)} chars)")
    else:
        print("About page already has custom content; leaving untouched.")


if __name__ == '__main__':
    seed_about()
