"""
Idempotent seed script for portfolio/archive project pages.
No GitHub links or download files are forced onto entries by design.
The 7 repository-backed project pages are updated with full source-verified
documentation while preserving any existing download links or GitHub URLs.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectCategory


def seed():
    cat_games, _ = ProjectCategory.objects.get_or_create(
        slug='games',
        defaults={
            'name': 'Games & Interactive',
            'order': 1,
            'description': 'Interactive games and prototypes.',
        },
    )
    cat_tools, _ = ProjectCategory.objects.get_or_create(
        slug='desktop-tools',
        defaults={
            'name': 'Desktop Tools',
            'order': 2,
            'description': 'Native desktop applications and companions.',
        },
    )
    cat_series, _ = ProjectCategory.objects.get_or_create(
        slug='series',
        defaults={
            'name': 'Online Series',
            'order': 3,
            'description': 'Original online series and narrative projects.',
        },
    )
    cat_archives, _ = ProjectCategory.objects.get_or_create(
        slug='web-archives',
        defaults={
            'name': 'Web & Archives',
            'order': 4,
            'description': 'Interactive web platforms and digital archives.',
        },
    )
    cat_novels, _ = ProjectCategory.objects.get_or_create(
        slug='novels-writing',
        defaults={
            'name': 'Novels & Writing',
            'order': 5,
            'description': 'Original fiction, novels, and long-form writing projects.',
        },
    )

    # Entries left untouched when already present (get_or_create)
    placeholder_projects = [
        {
            'slug': 'nesd',
            'defaults': {
                'title': 'NESD',
                'project_type': cat_series,
                'tagline': 'An original online series. Details and releases forthcoming.',
                'description': (
                    'NESD is a new original online series currently in development.\n\n'
                    'This page serves as a placeholder in the HudIsThinking archive. '
                    'More details will be added as the series develops.'
                ),
                'version': 'In Development',
                'platform': 'Online Series',
                'system_requirements': '',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-12-19',
                'meta_description': 'NESD — an original online series by HudIsThinking.',
            },
        },
    ]

    for entry in placeholder_projects:
        obj, created = Project.objects.get_or_create(
            slug=entry['slug'],
            defaults=entry['defaults'],
        )
        print(f"Project (keep): {obj.title} (slug={obj.slug}, created={created})")

    # 7 Repository-Backed Projects — Full Source-Verified Content
    expanded_projects = [
        {
            'slug': 'arch-monochrome-shell',
            'title': 'Arch Linux Monochrome Shell & Wallpapers',
            'seo_title': 'Arch Linux Monochrome Shell — Hyprland Fan Desktop Setup',
            'project_type': cat_tools,
            'tagline': 'Unofficial fan-made Arch Linux Hyprland & Quickshell monochrome desktop environment inspired by Hypno’s Lullaby / Monochrome. Zero affiliation.',
            'version': 'Fan Setup',
            'platform': 'Arch Linux (Hyprland / Wayland)',
            'system_requirements': 'Arch Linux, Hyprland, Quickshell, mpv, GTK',
            'release_date': '2026-12-17',
            'focus_keyword': 'Arch Linux monochrome shell',
            'meta_description': 'Unofficial fan-made Arch Linux monochrome shell for Hyprland and Quickshell with interactive wallpapers, audio controllers, and full creator credits.',
            'description': (
                '> **Fan Project Disclaimer & Takedown Notice**\n'
                '> This is an **unofficial, non-commercial personal fan project** built solely as a custom desktop tribute. '
                '**I do not make money off this project in any way, shape, or form.** '
                'I am **not affiliated with, endorsed by, or associated with** *Happy Bunnies Studios*, *Cabinet of Novelties*, '
                'the *Hypno’s Lullaby Reboot* team, original *Hypno’s Lullaby* creators, *Friday Night Funkin’*, or *Pokémon / Nintendo / The Pokémon Company*. '
                'All characters, art, music, and audio belong entirely to their respective creators and rights holders.\n'
                '>\n'
                '> **Immediate Takedown Request:** If you are a creator or rights holder and would like any artwork, audio, reference, or this page removed, '
                'email **[Support@hudisthinking.com](mailto:Support@hudisthinking.com)** and it will be taken down immediately.\n\n'
                '---\n\n'
                'A custom **Arch Linux monochrome shell** built for **Hyprland** and **Quickshell**, combining animated Wayland wallpapers, '
                'interactive desktop animations, event-driven audio controllers, and native GTK/C utilities.\n\n'
                '### Included Desktop Components\n'
                '- **Quickshell Interactive Wallpapers (`quickshell/`)** — Multiple monochrome wallpaper presets (Painted Gold, No More / Head Rip, Sprites, '
                'and an interactive Snow/Void preset featuring typing trial words, animation triggers, and custom login/startup screens).\n\n'
                '![Interactive typing trial minigame overlay on the Arch Linux monochrome shell](/static/images/projects/arch-shell-trial.png)\n\n'
                '- **Unified Theme & Event-Driven Audio (`bin/`)** — Preset switchers (`theme-switch`, `theme-wallpaper`, `theme-lock`, `theme-startup`), '
                '`monochrome-bgm` (listens on Hyprland IPC `socket2` to play/pause per-preset desktop music with 0% idle CPU when covered), and '
                '`mono-anim-sfx` (independent SFX player via `mpv` that stays silent over fullscreen/covered windows).\n'
                '- **Native GTK / C Control Panel & Utilities (`src/`)** — `bg-control.c` (preset switcher, music & SFX toggles, volume slider, and '
                'animation test triggers including *Vomit*, *Jumpscare*, *No More*, *Snow Void*, *Floating Head*, *Typing Trial*, and *Summon Celebi*), '
                '`desktop-icons.c`, `taskbar-sparks.c`, and shared monochrome CSS styling (`theme_css.h`).\n\n'
                '![Background and Music Control GTK panel for the monochrome shell](/static/images/projects/arch-shell-control.png)\n\n'
                '![Summon Celebi desktop animation preset](/static/images/projects/arch-shell-celebi.png)\n\n'
                '![Monochrome game over animation frame](/static/images/projects/arch-shell-gameover.png)\n\n'
                '---\n\n'
                '### Full Credits — Hypno’s Lullaby Reboot / Happy Bunnies Studios\n'
                'Please check out and support the official creators and community:\n'
                '- **Official Website:** [cabinetofnovelties.com →](https://cabinetofnovelties.com/)\n'
                '- **Official Discord:** [discord.gg/cabinetofnovelties →](https://discord.gg/cabinetofnovelties)\n'
                '- **GameBanana Mod Page:** [gamebanana.com/mods/696957 →](https://gamebanana.com/mods/696957)\n'
                '- **Funkipedia Mods Wiki:** [Friday Night Funkin’ Lullaby →](https://fridaynightfunking.fandom.com/wiki/Friday_Night_Funkin%27_Lullaby)\n\n'
                '**Directors / Owners**\n'
                '- [BeefStarchJello](https://x.com/beefstarchjello) (Director / Owner), '
                '[anniebuue](https://x.com/anniebuue) (Director / Owner)\n'
                '- **Former Directors (Earlier Development Stages):** legole0, ScorchVx, Gibz, TerminalRepo, SimplyCrispy\n\n'
                '**Writers**\n'
                '- [BeefStarchJello](https://x.com/beefstarchjello) (Lead Story Writer), '
                '[icdnis](https://x.com/anniebuue) (Lead Story Writer), '
                '[DooDii](https://x.com/D00_D11), Wrathstetic, '
                '[HarleyEggu](https://x.com/HarleyEggu), '
                '[Gibz](https://x.com/9766Gibz)\n\n'
                '**2D Artists**\n'
                '- [BeefStarchJello](https://x.com/beefstarchjello) (Art/Story Director), '
                '[DooDii](https://x.com/D00_D11) (Art Lead & Supervisor), '
                '[acecre4m](https://x.com/acecre4m_), '
                '[burritobaptizer](https://x.com/burritobaptizer), '
                '[BananaCrust](https://x.com/IsCrust), '
                '[graev](https://x.com/infinitydeaft), '
                '[KixelArt](https://x.com/KixelArt), '
                '[maboi9798](https://x.com/M_boi9798), '
                '[pictospark](https://x.com/pictospark), '
                '[ScorchVx](https://x.com/ScorchVx), '
                '[Sector03](https://x.com/Sector03_), '
                '[snootilous](https://x.com/snootilous), '
                '[TypicalEmerald](https://x.com/typicalemerald)\n\n'
                '**3D Artists**\n'
                '- bruhmomentt, '
                '[burritobaptizer](https://x.com/burritobaptizer), '
                '[CRUST](https://x.com/IsCrust), '
                '[HarleyEggu](https://x.com/HarleyEggu), '
                '[Jack-0_](https://x.com/Jackin0ff_), '
                '[MEGAF0XX](https://x.com/MEGAF0XX), '
                '[pictospark](https://x.com/pictospark), '
                '[punkshop09k](https://x.com/punkshop09k), '
                '[TottuDento23](https://x.com/TDento23_I)\n\n'
                '**Composers**\n'
                '- [eden_essence](https://www.youtube.com/@eden_essence), '
                '[greggreg](https://x.com/gregnantmen), '
                '[kylevimusic](https://www.youtube.com/@kylevimusic/videos), '
                '[MarStarBro](https://www.youtube.com/@MarStarBro), '
                '[scrumbo_](https://www.youtube.com/@scrumbo_2096), '
                '[smileysqueak](https://www.youtube.com/@smileysqueak), '
                '[STURMVIDEO](https://www.youtube.com/@churgneygurgney9895), '
                '[wrathstetic](https://www.youtube.com/results?search_query=wrathstetic)\n\n'
                '**Programmers**\n'
                '- [anniebuue](https://x.com/anniebuue) (Programming Direction), '
                '[BeefStarchJello](https://x.com/beefstarchjello), '
                '[BreezyMelee](https://x.com/BreezyMelee), '
                '[cherrythecool](https://x.com/cherrythecool), '
                '[Jrguy](https://x.com/WhyNotJrguy), '
                '[legole0](https://x.com/legole0), '
                '[lunarcleint](https://x.com/lunarcleint), '
                '[rushillbun](https://x.com/confusedbluebis)\n\n'
                '**Charters (Godot Rubicon Engine)**\n'
                '- [legole0](https://x.com/legole0), '
                '[gibz679](https://x.com/9766Gibz)\n\n'
                '**Voice Actors**\n'
                '- [BeefStarchJello](https://x.com/beefstarchjello) (The Collector, Gold, Hex Maniac), '
                '[RedTV53](https://x.com/RedTv_53) (Hypno), '
                '[Katastrophii](https://x.com/VapurrwaveFoxxo) (Girlfriend), '
                'Bakyura (Serena)\n\n'
                '**Special Thanks**\n'
                '- [TrainerDerek](https://x.com/Trainer_Derek) (Creator of *Hypno’s Lullaby*), '
                '[Banbuds](https://x.com/Banbuds) (Original creator of the mod), '
                'firubii (Note system derived from *HoloFunk*), '
                '[CodenameEngine](https://x.com/FNFCodenameEG) (Charts done through engine), '
                'and **Legacy Lullaby Developers**.\n\n'
                '---\n\n'
                '*Personal non-commercial fan setup — I do not make money off it in any way, shape, or form, and it is not sold or redistributed. For any credit correction or immediate removal request, contact '
                '[Support@hudisthinking.com](mailto:Support@hudisthinking.com).*\n'
            ),
        },
        {
            'slug': 'polygambit',
            'title': 'Polygambit',
            'seo_title': 'Polygambit — Minimalist Geometry Roguelike (Godot 4.8)',
            'project_type': cat_games,
            'tagline': 'A minimalist kinetic polygon-synergy roguelike built in Godot 4.8 around Isometry vs. Vibrance.',
            'version': 'Desktop Build',
            'platform': 'Windows x64 / Linux x86_64 (Godot 4.8)',
            'system_requirements': 'Windows or Linux x86_64 (GL Compatibility renderer)',
            'release_date': '2026-12-23',
            'focus_keyword': 'polygambit',
            'meta_description': 'Polygambit is a minimalist geometry roguelike built in Godot 4.8 centered on Isometry vs. Vibrance, kinetic polygon synergies, archetype upgrades, and sandbox mode.',
            'description': (
                '**Polygambit** is a minimalist kinetic **geometry roguelike** built in **Godot 4.8** (`gl_compatibility`) '
                'around the interplay between **Isometry** and **Vibrance**. Every playable unit is a strictly closed, '
                'straight-edged 2D polygon arranged by vertex complexity along the violet-to-red electromagnetic spectrum.\n\n'
                '![Polygambit Round 20 Boss fight and Vibro-Viruses](/static/images/projects/polygambit-gameplay.png)\n\n'
                '### Core Systems & Shape Roster\n'
                '- **Kinetic Polygon Archetypes** — Sorted sequentially by exact vertex count, spanning **Triangle**, '
                '**Chevron**, **Rhombus**, **Square**, **Parallelogram**, **Kite**, **Trapezoid**, **Pentagon**, '
                '**Hexagon**, **Hourglass**, **Octagon**, **Star**, **Compass Rose**, and the 32-edge **Dioctogram** '
                'Dust generator.\n\n'
                '![Polygambit shape roster cards including Triangle, Chevron, Rhombus, Square, Parallelogram, and Kite](/static/images/projects/polygambit-shapes.png)\n\n'
                '- **Shape Variants & Steering Modes** — Four visual variants (`SOLID`, `HOLLOW`, `CORE`, `SPLIT`) paired '
                'with distinct steering behaviors (`DRIFTER`, `BEACON`, `FOLLOWER`, `FORWARD`, `REPELLER`, `GRAVITY_WELL`, '
                '`ORBITER`, and `RICOCHET`).\n'
                '- **Stationary Machines vs. Kinetic Runners** — Balance anchored utility polygons (such as Pentagons, '
                'Squares, Octagons, and Compass Roses) against autonomous roaming and bouncing pieces.\n\n'
                '![Constellation Draft screen: choose your starting prism](/static/images/projects/polygambit-draft.png)\n\n'
                '### Upgrades, Events & Modes\n'
                '- **Shared Archetype Upgrades** — Permanent run upgrades (`ShapeUpgrades`) modify flat and percentage '
                'Vibrance, Isometry, movement speed, rotation, body size, range, and buff caps/durations across every '
                'existing and future body of that archetype.\n'
                '- **Merging, Actions Shop & Vibro Virus** — Combine shapes through the merge confirmation flow, spend '
                'Dust on active abilities (*Vibrance Pulse*, *Saturation Splat*, *Isometric Isotope*) in the Actions Shop, '
                'handle dynamic **Events**, and contend with the **Vibro Virus** simulation.\n\n'
                '![Polygambit Actions Shop with Vibrance Pulse, Saturation Splat, and Isometric Isotope](/static/images/projects/polygambit-actions.png)\n\n'
                '- **Big-Number Wave Scaling & Run Logs** — Dedicated `BigNum` math, wave scheduling, round tallies, '
                'seedable RNG streams, and a **Runs Browser** backed by run history logging.\n'
                '- **Tutorial Trials, Mechanics Book & Sandbox Mode** — Built-in interactive trials, a 24-page in-game '
                'reference codex, hover tooltips, shape inspector, and full sandbox tools for testing synergies freely.\n\n'
                '![Polygambit 24-page Game Mechanics Book](/static/images/projects/polygambit-book.png)\n\n'
                '### Architecture & Tech Stack\n'
                '- **Engine** — **Godot 4.8** (`GL Compatibility` renderer, 1920×1080 base viewport with scalable stretch, '
                'MSDF fonts on pure black).\n'
                '- **Codebase Structure** — Cleanly separated into `src/core/` (state, RNG, events, BigNum), `src/data/` '
                '(roster, waves, upgrade cards), `src/sim/` (spatial grid, geometry, physics, virus), `src/view/` '
                '(arena renderer, optical assets), `src/ui/` (modals, inspector, sandbox), and `src/audio/` (custom OGG '
                'themes and CC0 SFX).\n'
                '- **Target Platforms** — Export presets configured for **Windows x64** and **Linux x86_64**.\n\n'
                '### Current Status\n'
                'Native Windows and Linux desktop builds exist in development. Public release distribution will be linked '
                'here once membership/release hosting is opened.\n'
            ),
        },
        {
            'slug': 'enmity',
            'title': 'Enmity',
            'seo_title': 'Enmity — Original Fantasy Novel by Hudson Amaral',
            'project_type': cat_novels,
            'tagline': 'An original fantasy novel of intrigue, redemption, and shifting perspectives following Frigjoringen over the crime-ridden city of Aragost.',
            'version': 'In Progress',
            'platform': 'Novel / Official Site',
            'system_requirements': '',
            'release_date': '2026-12-19',
            'focus_keyword': 'enmity',
            'meta_description': 'Enmity is an original fantasy novel by Hudson Amaral centered on Frigjoringen, the crime-ridden city of Aragost, dual POV storytelling, and fresh worldbuilding.',
            'description': (
                '**Enmity** is the primary original fantasy novel in development by **Hudson Amaral**, '
                'hosted with progress logs, characters, lore, and community features at '
                '[enmitynovel.com](https://enmitynovel.com/).\n\n'
                '### Premise\n'
                '*Enmity* is a tale of intrigue and redemption centered on **Frigjoringen**, a reluctant prince '
                'thrust into power over the crime-ridden city of **Aragost**. As chaos engulfs a once-proud city, '
                'Frigjoringen is forced to confront its fractured present while unraveling the shadowy past behind '
                'its downfall — uncovering hidden truths about Aragost’s dark history and his own family legacy.\n\n'
                '### What Sets It Apart\n'
                '- **Original Fantasy Worldbuilding** — Built as a love letter to the fantasy genre pushed in fresh '
                'directions, featuring original creatures, biomes, cultures, and the world of **Erhodr**.\n'
                '- **Mid-Story Perspective Shift** — Around the halfway mark, the narrative splits to introduce a '
                'second point of view that recontextualizes everything readers thought they knew, turning dual POV '
                'into a structural engine rather than a gimmick.\n'
                '- **Built to Avoid Predictability** — Intentionally steers away from tired fantasy tropes and '
                'telegraphed arcs, unfolding through its own internal logic.\n\n'
                '### Explore the Official Site\n'
                '![Enmity Novel Official Website preview](/static/images/projects/enmity-site.png)\n\n'
                '- [Official Home — enmitynovel.com →](https://enmitynovel.com/)\n'
                '- [Characters & Lore →](https://enmitynovel.com/characters/)\n'
                '- [Progress Blog & Updates →](https://enmitynovel.com/blog/)\n'
                '- [Artwork Gallery →](https://enmitynovel.com/gallery/)\n'
                '- [Community Forums →](https://enmitynovel.com/forums/)\n\n'
                '### Current Status\n'
                'Plotting is nearly complete with ongoing updates published directly on '
                '[enmitynovel.com](https://enmitynovel.com/).\n'
            ),
        },
        {
            'slug': 'terminal-trader-game',
            'title': 'Terminal Trader',
            'seo_title': 'Terminal Trader — Indie Stock Trading Game (Offline Sim)',
            'project_type': cat_games,
            'tagline': 'An offline indie stock trading game and financial empire simulator with dividends, bonds, real estate, EZ-Biz management, and 100 achievements.',
            'version': '1.0.6',
            'platform': 'Web / Android (Offline)',
            'system_requirements': 'Modern browser or Android device (offline local saves, no account required)',
            'release_date': '2026-08-17',
            'focus_keyword': 'indie stock trading game',
            'meta_description': 'Terminal Trader is an offline indie stock trading game and CRT financial simulator with stocks, dividends, bonds, businesses, real estate, and 100 achievements.',
            'description': (
                '**Terminal Trader** is an offline **indie stock trading game** and terminal-styled financial empire '
                'simulator built around deep market progression, zero advertising, and no account requirements. If you '
                'want a focused **stock trading game** where every save stays locally on your device, you climb from '
                '`$100` to `$1 quadrillion` in peak net worth through disciplined trading, income investing, and '
                'business expansion.\n\n'
                '### Core Systems & Gameplay\n'
                '- **Stocks, Dividends & Bonds** — Trade equities, collect dividend income, manage fixed-income sovereign '
                'and corporate bond positions (from AAA Tellar Notes to high-yield recovery bonds), and react to evolving '
                'market conditions and news alerts.\n\n'
                '![Terminal Trader Bond Market panel](/static/images/projects/terminal-trader-bonds.png)\n\n'
                '![Terminal Trader 100-tick Market Report](/static/images/projects/terminal-trader-report.png)\n\n'
                '- **EZ-Biz Business Management (v5.0 Expansion in Source)** — Built directly inside the bottom `BUSINESS` section: '
                'evaluate live market offers, operate owned portfolios across **Retail Store**, **Fast Food**, **Manufacturing**, '
                'and **Boltex Shipping**, hire **managers with distinct traits**, handle supplies, equipment, and incidents, '
                'and scale ownership caps from 1 business up to a hard cap of **15 businesses**.\n\n'
                '![EZ-Biz Business Development Terminal](/static/images/projects/terminal-trader-ezbiz.png)\n\n'
                '- **Real Estate & Sector Map** — Invest across the **Chickenten United Sectors** (*West Reach*, *Gulf Reach*, '
                '*Crestfall*, *Cluckholm*, and *Cape Peck*) via a dedicated `estate.js` subsystem.\n\n'
                '![Chickenten United Sectors interactive map](/static/images/projects/terminal-trader-map.png)\n\n'
                '- **Analyst Division & Team Roster** — Hire junior-to-senior analysts for directional stock projections, '
                'manage contractors and specialists (*raise requests*, *morale*, *active projects*), and track updates through '
                'the inbox and news feed.\n\n'
                '![Terminal Trader Analyst Division stock projections](/static/images/projects/terminal-trader-analyst.png)\n\n'
                '![Terminal Trader Team and Contractors roster](/static/images/projects/terminal-trader-team.png)\n\n'
                '- **Chicken Mascot & Minigame** — Complete with the animated terminal chicken mascot and built-in side minigame.\n\n'
                '![Terminal Trader sleeping chicken mascot](/static/images/projects/terminal-trader-chicken.png)\n\n'
                '![Terminal Trader chicken minigame](/static/images/projects/terminal-trader-minigame.png)\n\n'
                '- **100 Achievements (15 Secret)** — Independent achievement state ledger reading real gameplay snapshots across '
                '10 categories:\n'
                '  - Stocks & trading (13), Dividends (8), Bonds (8), Businesses (14), Real estate (14)\n'
                '  - Wealth & progression (20), Spending & financial records (8), Minigame & cosmetics (5), Unusual & failure (5), '
                'Cross-system diversification (5)\n'
                '- **Wealth Ladder Milestones** — Track peak net worth from `$100` → `$1K` → `$100K` → `$1M` → `$1B` → `$1T` → `$1Q`.\n\n'
                '### Privacy & Offline Save Design\n'
                'Terminal Trader intentionally runs without remote user accounts, telemetry profiles, or ads. '
                'Progress is persisted through a dedicated `save-system.js` and `native-save-storage.js` adapter '
                'using local application storage (Capacitor filesystem on Android and local storage on desktop browsers).\n\n'
                '### Architecture & Tech Stack\n'
                '- **Core Runtime** — Vanilla JavaScript, modular HTML/CSS (`game.js`, `business.js`, `estate.js`, `achievements.js`, `traits.js`, `save-system.js`).\n'
                '- **Responsive Design** — Dedicated `mobile-responsive.css` and UI token layer (`ui-tokens.css`) audited for phone and desktop viewports.\n'
                '- **Audio & Polish** — Embedded `.ogg` soundtrack cues and custom icon branding.\n\n'
                '### Current Status\n'
                'Version `1.0.6` is shown live above, with the `v5.0 EZ-Biz` business management subsystem actively developed in source.\n'
            ),
        },
        {
            'slug': 'tactical-deck-architect',
            'title': 'Tactical Deck Architect',
            'seo_title': 'Tactical Deck Architect — Philosophical Deckbuilder Game',
            'project_type': cat_games,
            'tagline': 'A philosophy-driven tactical card game and deckbuilder featuring 9 epistemology paradigms, rhetoric mechanics, and a 2.5D board.',
            'version': 'Prototype',
            'platform': 'Web App (React + Vite)',
            'system_requirements': 'Modern desktop web browser',
            'release_date': '2026-08-20',
            'focus_keyword': 'philosophical deckbuilder',
            'meta_description': 'Tactical Deck Architect is a philosophical deckbuilder game featuring 9 epistemology paradigms, terrain domains, rhetoric cards, NPC AI, and a 2.5D interactive board.',
            'description': (
                '**Tactical Deck Architect** is a philosophical deckbuilder game and tactical card prototype '
                'where schools of epistemology, theories of morality, and rhetorical maneuvers replace traditional '
                'fantasy spells on an interactive 2.5D board.\n\n'
                '### 3×3 Epistemology Character Selection\n'
                'Before building a deck, players select from **3 families of 3 philosophical paradigms** — each granting '
                'distinct tactical triggers and orientation bonuses:\n'
                '- **Orientation of Inquiry** — *Empiricism*, *Rationalism*, *Pragmatism*\n'
                '- **Structure of Justification** — *Foundationalism*, *Coherentism*, *Infinitism*\n'
                '- **Knowledge Standard** — *Infallibilism*, *Fallibilism*, *Contextualism*\n\n'
                'For example, *Empiricism* triggers whenever Terrain changes, letting players reveal opponent Action or Rhetoric '
                'cards while amplifying Grounding point-manipulation effects.\n\n'
                '### Card Pools & Core Systems\n'
                '- **Structured Philosophical Decks** — Dedicated card sets covering **Domain / Terrain** (13 entries), '
                '**Moral Grounding** (12), **Moral Reality** (12), **Theory of Time** (6), **Moral Judgment**, **Universals**, '
                'and **Rhetoric** maneuvers.\n'
                '- **Dedicated Resolution Engine (`src/engine/`)** — Separate subsystems for `domainSystem`, `pointSystem`, '
                '`queueSystem`, `resolutionEngine`, `responseSystem`, `rhetoricSystem`, `twofoldSystem`, and `turnManager`.\n'
                '- **NPC AI Opponent (`src/logic/npcAI.js`)** — Automated opponent decision-making for solo testing and match play.\n'
                '- **Interactive 2.5D Board & 3D Carousels** — Custom `game25d/`, `Carousel3D`, cosmic backdrop, deck command HUD, '
                'and a dedicated `TestMode` page for validating card interactions.\n'
                '- **Victory Profiles & Deck Storage** — Persistent local build saving via `buildStorage.js` with structured deck overviews.\n\n'
                '### Architecture & Tech Stack\n'
                '- **Frontend** — React, Vite, Tailwind CSS, Radix UI primitives, Lucide icons.\n'
                '- **Game Logic** — Decoupled pure-JS engine modules under `src/engine/` and transcribed card definitions under `src/data/`.\n'
                '- **Audio & UI** — Global interaction audio hooks (`GlobalInteractionAudio.jsx`) and glass-panel HUD components.\n\n'
                '### Current Status\n'
                'Archived prototype under active consideration for a clean ground-up rebuild. '
                'Source code is kept privately for now; standalone web/desktop builds are not yet published.\n'
            ),
        },
        {
            'slug': 'argument-board-app',
            'title': "The Detective's Belief Board",
            'seo_title': "The Detective's Belief Board — Argument Mapping Board",
            'project_type': cat_archives,
            'tagline': 'An interactive cork-board argument mapping app for visualizing claims, premises, beliefs, and connections.',
            'version': '0.1.0',
            'platform': 'Web Browser (React + TypeScript)',
            'system_requirements': 'Modern desktop web browser',
            'release_date': '2026-10-30',
            'focus_keyword': 'argument mapping board',
            'meta_description': "The Detective's Belief Board is an interactive cork-board argument mapping board built with React, TypeScript, Vite, and lz-string shareable board state.",
            'description': (
                "**The Detective's Belief Board** (Argument Board App) is an interactive **argument mapping board** "
                'styled like an investigator’s physical corkboard — built for laying out philosophical claims, '
                'supporting premises, objections, and visual connections in one spacious workspace.\n\n'
                '### Visual Workspace & Design Philosophy\n'
                'Designed for full visual immersion: collapsible toolbars and control icons stay translucent and fade '
                'out gently as your cursor moves away, turning solid only on hover so your actual map of ideas always '
                'owns the screen.\n\n'
                '![Inspector drawer open on The Detective\'s Belief Board](/static/images/projects/argument-board-app-drawer.png)\n\n'
                '### Key Features\n'
                '- **Textured Cork-Board Canvas** — Drag, organize, and inspect interconnected argument nodes across a '
                'high-resolution corkboard surface with custom canvas math and graph layout helpers (`canvasMath.ts`, `graphLayout.ts`).\n'
                '- **Inspector Drawer & Editing** — Click any node to open the collapsible side drawer for editing claims, '
                'metadata, and structured relationships without cluttering the main board.\n'
                '- **Annotations & Onboarding** — Dedicated annotation overlays and a built-in interactive tutorial flow '
                'helping new users construct their first belief graph quickly.\n'
                '- **Portable & Shareable State** — Save boards locally and compress/export structured JSON snapshots using '
                '`lz-string` compression (`storage.ts`) with no server account required.\n'
                '- **Starter Board** — Ships with an `initialBoard.ts` layout so you can immediately explore how premises '
                'and connections behave before building from scratch.\n\n'
                '### Architecture & Tech Stack\n'
                '- **Frontend** — React 18, TypeScript 5.6, Vite 5, Tailwind CSS 3.4, Lucide icons.\n'
                '- **State & Math** — Typed graph schemas (`src/types/argument.ts`), custom layout utilities, and `lz-string` serialization.\n'
                '- **Components** — Modular structure across `annotations/`, `canvas/`, `controls/`, `inspector/`, and `tutorial/`.\n\n'
                '### Running Locally & Status\n'
                'Currently at version `0.1.0` and launched locally via `npm run dev` (or `launch.bat` on Windows). '
                'Future releases may ship as a hosted interactive tool or packaged build.\n'
            ),
        },
        {
            'slug': 'nesd-archive',
            'title': 'NESD Archive',
            'seo_title': 'NESD Archive — Dossiers, Field Sites & Records Platform',
            'project_type': cat_archives,
            'tagline': 'A Django archival web platform housing NESD dossiers, field sites, personnel records, logs, footnotes, and protected media.',
            'version': 'Archive',
            'platform': 'Web (Django 6.1 / Cloud Run)',
            'system_requirements': 'Any modern web browser',
            'release_date': '2026-12-19',
            'focus_keyword': 'NESD archive',
            'meta_description': 'The NESD Archive is a dedicated Django archival web application organizing dossiers, field sites, researchers, log entries, footnotes, and revision history.',
            'description': (
                'The **NESD Archive** is a standalone archival web application built to organize, cross-reference, '
                'and preserve companion records for the original **NESD** online series. Designed with restraint '
                'and formal record structure, it behaves like an institutional repository rather than a typical blog.\n\n'
                '![NESD Archive Record Series 04](/static/images/projects/nesd-archive-series.png)\n\n'
                '### Core Data Model & Record Types\n'
                'Every entry inside the archive links together through structured relational models:\n'
                '- **Record Series & Accession Codes** — Organized routes at `/archive/series/<series_code>/` and individual '
                'accession records at `/archive/<accession>/`.\n'
                '- **Dossiers & Modular Content Blocks** — Long-form documents assembled from ordered `ContentBlock` records, '
                'annotated with `Footnote` references and tracked via `RevisionEntry` history.\n'
                '- **Field Sites & Notes** — Indexed geographical/operational locations (`/sites/<site_code>/notes/`) linked '
                'directly to associated records.\n'
                '- **Personnel & Researchers** — Directory of researcher profiles (`/personnel/<personnel_id>/notes/`) '
                'cross-linked across dossiers and logs.\n'
                '- **Coordinating Bodies & Historical Excerpts** — Institutional entries (`/coordination/`) and chronological '
                'primary excerpts (`/historical-records/`).\n'
                '- **Log Entries & Access Control** — Custom `AccessAccount` authentication gating visibility and serving '
                'restricted files through a dedicated `/protected-media/<block_id>/` view.\n\n'
                '### Architecture & Tech Stack\n'
                '- **Backend** — Python, **Django 6.1.4**, Gunicorn 27, Whitenoise 6.12, Markdown 3.11.\n'
                '- **Deployment** — Containerized with `Dockerfile`, `docker-entrypoint.sh`, and `cloudbuild.yaml` targeting Google Cloud Run.\n'
                '- **Privacy & Indexing** — Ships with its own `robots.txt` view and protected media middleware so restricted '
                'records stay properly isolated from public crawlers.\n\n'
                '### Current Status\n'
                'Actively maintained companion platform alongside the broader NESD series. Access and public record rollouts '
                'will expand as the series develops.\n'
            ),
        },
        {
            'slug': 'hud',
            'title': 'H.U.D. (Honed User Directory)',
            'seo_title': 'H.U.D. — Honed User Directory & Local Command Center',
            'project_type': cat_tools,
            'tagline': 'A private cyberpunk local command center (Nebula OS) with 8 cyberdeck decks, [[WikiLink]] knowledge graph, Document PiP, and NIX.',
            'version': 'Private Build',
            'platform': 'Local / Private OS (Python + FastAPI)',
            'system_requirements': 'Python 3.10+, modern Chromium-based browser for Document PiP',
            'release_date': '2026-10-30',
            'focus_keyword': 'command center',
            'meta_description': 'H.U.D. (Honed User Directory) is a private FastAPI local command center featuring 8 cyberdeck modules, a [[WikiLink]] graph, Document PiP, and OC companion NIX.',
            'description': (
                '**H.U.D. (Honed User Directory / Nebula OS)** is a private, standalone local operating system and cyberdeck '
                'command center designed to unify personal software projects, notes, system telemetry, media, and AI tooling '
                'under one fast browser interface.\n\n'
                '![Nebula OS Warp Gate launch screen for H.U.D.](/static/images/projects/hud-warp-gate.png)\n\n'
                '### Meet NIX — Original Character & H.U.D. Companion\n'
                'At the heart of H.U.D. is **NIX**, my original character (**OC**) and built-in cyberdeck companion. '
                'Running inside the **NIX Omni-Agent Holo-Hub**, NIX sits alongside you across the whole environment to '
                'route commands, summarize projects, jump between decks, and keep context organized.\n\n'
                '![NIX Omni-Agent Holo-Hub inside H.U.D.](/static/images/projects/hud-nix.png)\n\n'
                '- **Holo-Hub Tabs** — `[CHAT]`, `[PORTALS]`, `[CONNECTIONS]`, `[PERSONA]`, `[MEMORY]`, and `[API & CONFIG]`.\n'
                '- **Quick Directives** — One-click shortcuts for Console, Browser, Tasks, Scale Large, and Summarize Project, '
                'plus live token/cost telemetry with **Token-Saver** mode and memory reset controls.\n\n'
                '![H.U.D. Apps Deck featuring NIX companion artwork](/static/images/projects/hud-apps-deck.png)\n\n'
                '### The 8 System Access Portal Modules\n'
                '1. **Project Explorer** — Full-screen workspace browser with live search filters, file inspector tree, and split-view Markdown editing.\n'
                '2. **Task Matrix** — Priority task queue and workflow tracker.\n'
                '3. **System Terminal** — Raw cyberdeck CLI & live diagnostics.\n'
                '4. **System Config** — Display scaling, theme creation, and warp transition controls.\n'
                '5. **Netrunner Browser** — Cyber web navigator and note clipper.\n'
                '6. **NIX Nexus Cockpit** — AI companion assistant and multi-step workflows.\n'
                '7. **Media Deck** — Local audio & video vault with integrated `yt-dlp` workflows.\n'
                '8. **Apps Deck** — Switchable launcher for portable games, `.exe`s, `.apk`s, and local HTML tools.\n\n'
                '### Core Technical Capabilities\n'
                '- **Automated `[[WikiLink]]` Knowledge Constellation** — Regex-powered scanner traverses notes and project '
                'files to generate an interactive physics-driven constellation graph linking related ideas.\n'
                '- **Micro-OS Pop-Out (Document PiP Engine)** — Uses the native Chromium `documentPictureInPicture` API '
                'to detach a compact always-on-top mini dashboard (quick terminal, task checklist, and live monitors) '
                'with bidirectional state sync back to the main store.\n'
                '- **Real-Time Telemetry** — Streams live CPU, RAM, network, and clock telemetry via `psutil` and watches '
                'workspace changes with `watchfiles`.\n\n'
                '![H.U.D. Nebula-OS kernel initialization screen](/static/images/projects/hud-boot.png)\n\n'
                '### Architecture & Tech Stack\n'
                '- **Backend** — Python 3.10+, **FastAPI**, Uvicorn, Pydantic, `psutil`, `watchfiles`, `httpx`, and `google-api-python-client`.\n'
                '- **Data Storage** — Lightweight local JSON store (`data/store.json`) for metadata, task matrices, and graph coordinates.\n'
                '- **Frontend** — Single-page cyberdeck template styled in void black, electric purple (`#a855f7`), and vivid fuchsia (`#d946ef`), '
                'with custom vanilla JS physics graphing (`static/js/app.js`).\n'
                '- **Testing** — Includes automated checks driven by `pytest` (`run_tests.bat`).\n\n'
                '### Current Status\n'
                '*Private internal tool — built for personal workflow orchestration and not publicly distributed.*\n'
            ),
        },
        {
            'slug': 'ant-game',
            'title': 'Underfoot — Ant Colony',
            'seo_title': 'Underfoot — 2D Hex Ant Colony Simulation Game',
            'project_type': cat_games,
            'tagline': 'A 2D flat-top hex ant-colony simulation game with 6 castes, spoil-dirt physics, water flooding, evolution traits, and rival colonies.',
            'version': '0.2.0',
            'platform': 'Web Browser (Desktop)',
            'system_requirements': 'Modern desktop web browser (zero install or build step)',
            'release_date': '2026-10-30',
            'focus_keyword': 'ant colony',
            'meta_description': 'Underfoot is a 2D hex-based ant colony simulation game featuring 6 ant castes, physical dirt excavation, fluid water physics, evolution traits, and rival colonies.',
            'description': (
                '**Underfoot — Ant Colony** is a deep 2D top-down **ant colony simulation game** built on a tessellating '
                'flat-top axial hex grid with procedural Canvas graphics. It runs directly in a desktop browser with zero '
                'install or build step — just open `index.html` or run `npm start`.\n\n'
                '### Caste & Reproduction System\n'
                'The founding queen is the colony’s sole fertile egg layer. Each egg locks its morph roll at lay time '
                'with a visible development bar in the world:\n'
                '- **Worker (65%)** — Generalist builder, digger, hauler, harvester, and brood caretaker (100 HP, 5 carry).\n'
                '- **Minor (10%)** — Ultra-fast (2.0× speed) lightweight courier and nurse specializing in food/water hauling.\n'
                '- **Media (10%)** — Sturdy intermediate worker morph (200 HP, 100 food/water capacity).\n'
                '- **Soldier (10%)** — Heavy mandible guard (250 HP, 20 damage) that patrols freshly dug tunnels and answers threats.\n'
                '- **Major (3%) & Supermajor (2%)** — Massive excavation/combat specialists (up to 500 HP, 40 damage, 5.0× dig speed) '
                'that excavate multiple adjacent blocks at once and require 3-block wide tunnels.\n\n'
                '### Excavation, Water & Living World\n'
                '- **Physical Dirt Conservation** — Dig orders support 1-, 7-, or 19-hex brushes in `O(1)` paint time. Every removed '
                'soil hex becomes a real dirt load hauled to connected dirt holes or spoilroom floors — material is never deleted.\n'
                '- **Dynamic Water & Deep Wells** — Tile water levels (`0–7`) flow and equalize between neighbors, thinning down to '
                '`0.5` before pausing. Built catchment reservoirs actively pull adjacent water to level `7.0` without leaking, '
                'and rare rock-enclosed deep wells hold 20 levels (~285 extractable water).\n'
                '- **Underground Ecology** — Unexcavable rock clusters, abandoned tunnels, glowing surface shafts, dormant creatures '
                '(worms, grubs, beetles) that activate only on reveal, harvestable corpses, and rival colonies.\n'
                '- **Feeder Ants & Evolution** — Assign dedicated feeders to keep the queen supplied and spend passive Evolution Points '
                'on traits covering digging, movement, combat, sensory range, and doubling feeder capacity (`1 → 2 → 4 → 8`).\n\n'
                '![Surface foraging hex map and colony HUD in Underfoot](/static/images/projects/ant-game-surface.png)\n\n'
                '### Controls\n'
                '- **D** Dig brush · **V** Select/Inspect · **A** Attack · **H** Harvest · **X** Cancel orders\n'
                '- **Space** Pause · **1× / 2× / 4×** Speed · **Scroll** Zoom · **Right/Middle Drag** Pan · **Home** Center camera\n\n'
                '### Architecture & Verification\n'
                'Strict separation between lightweight cell-based simulation, pathfinding, input, and Canvas rendering, '
                'backed by a Node test suite (`npm test`) and local browser Save/Load persistence.\n'
            ),
        },
        {
            'slug': 'interactive-writer',
            'title': 'Interactive Writer',
            'seo_title': 'Interactive Writer — Gamified Markdown Writing App',
            'project_type': cat_tools,
            'tagline': 'A zero-dependency local Markdown writing app with 11 mechanical keystroke sound packs, flow combos, XP perks, sprints, and analytics.',
            'version': 'Local Build',
            'platform': 'Local Web App (Linux / Cross-platform)',
            'system_requirements': 'Python 3 and a modern web browser',
            'release_date': '2026-12-19',
            'focus_keyword': 'markdown writing app',
            'meta_description': 'Interactive Writer is a local gamified Markdown writing app featuring 11 mechanical keyboard sound packs, combo flow meter, XP perks, coin shop, sprints, and analytics.',
            'description': (
                '**Interactive Writer** is a lightweight, zero-dependency, local dark-theme **gamified Markdown writing app** '
                'crafted for pure drafting momentum, tactile audio satisfaction, and distraction-free ownership of your notes.\n\n'
                '### Writing Experience & Audio\n'
                '- **Local Markdown Library** — Organize projects, folders, and `.md` notes with drag-and-drop reordering, '
                'inline `+N` / `+F` creation buttons, quick switcher (`Ctrl+P`), and live Markdown preview (`Ctrl+E`).\n'
                '- **11 Tactile Keystroke Sound Packs** — Real recorded mechanical switch and typewriter packs served from '
                '`web/sounds/` and triggered via the Web Audio API with zero perceptible latency.\n'
                '- **Local Music & 18 Ambience Categories** — Folder-based playlist player with seek, loop, and shuffle, '
                'plus 18 curated ambience presets with direct long-form audio links.\n\n'
                '![Local Music and Ambience player inside Interactive Writer](/static/images/projects/interactive-writer-music.png)\n\n'
                '### Momentum, Progression & Fair Play\n'
                '- **Combo / Flow Meter** — Builds dynamically while you stay in rhythm, shifts editor accent colors, '
                'and gently drains when you pause.\n'
                '- **Exponential XP, Levels & Roguelike Perks** — Every level-up unlocks a non-disruptive weighted-rarity '
                '3-choice upgrade button, cap-overflow coin compensation, and Lv 50+ exponential Cap Breakers.\n\n'
                '![Level-up roguelike 3-choice perk upgrade cards](/static/images/projects/interactive-writer-perks.png)\n\n'
                '- **Coin Shop (6 Rarity Tiers: Common → Mythic)** — Unlock **16 themes**, **11 custom canvas milestone FX**, '
                '**12 animated backdrops** (including *Astral Sky*), **16 fonts** (12 hosted locally), **16 titles**, and **6 active boosts**.\n\n'
                '![Interactive Writer Coin Shop showing themes from Common to Mythic](/static/images/projects/interactive-writer-shop.png)\n\n'
                '- **Anti-Paste Reward Gating** — Normal copy/paste stays fully functional for editing, but pasted text '
                'awards **0 XP, 0 coins, 0 combo, and 0 sprint credit** so every stat reflects real typing.\n\n'
                '### Sprints, Analytics & Data Safety\n'
                '- **Sprints & Ghost PBs** — Timed and word-target writing sprints racing against your own personal bests.\n'
                '- **Calendar & Word Analytics** — Monthly streak calendar logging daily XP, coins, and peak WPM, '
                'Top 25 word frequency tracker with custom omit list, per-word milestones, and project/folder/note word targets.\n'
                '- **Isolated Test Mode** — Practice freely in a 0 XP / 0 coin sandbox without touching your real stats or notes.\n'
                '- **Local-First Protection** — Saves and backups (`.meta/`), notes (`library/`), and audio (`music/`) '
                'are strictly git-ignored so updates never overwrite your writing.\n\n'
                '### Architecture & Running Locally\n'
                'Served by a single self-contained Python backend (`server.py` + `web/`) with zero external package installs — '
                'launch via `./run.sh` and open `http://127.0.0.1:4173`.\n'
            ),
        },
    ]

    for data in expanded_projects:
        slug = data['slug']
        existing = Project.objects.filter(slug=slug).first()
        content_fields = {
            'title': data['title'],
            'seo_title': data.get('seo_title', '')[:70],
            'project_type': data['project_type'],
            'tagline': data['tagline'],
            'description': data['description'],
            'version': data['version'],
            'platform': data['platform'],
            'system_requirements': data['system_requirements'],
            'release_date': data['release_date'],
            'meta_description': data['meta_description'][:160],
            'focus_keyword': data['focus_keyword'],
            'is_published': True,
        }
        if existing:
            for k, v in content_fields.items():
                setattr(existing, k, v)
            existing.save()
            print(f"Project (updated): {existing.title} (slug={slug})")
        else:
            obj = Project.objects.create(slug=slug, **content_fields, show_download_button=False)
            print(f"Project (created): {obj.title} (slug={slug})")

    print("--- PROJECTS SEED COMPLETE ---")


if __name__ == '__main__':
    seed()
