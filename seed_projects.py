"""
Idempotent seed script for portfolio/archive project pages.
Uses get_or_create so edits made in Django Admin are never overwritten.
No GitHub links are attached to these entries by design.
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

    projects = [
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
        {
            'slug': 'nesd-archive',
            'defaults': {
                'title': 'NESD Archive',
                'project_type': cat_archives,
                'tagline': 'Companion archival platform for NESD dossiers, field sites, logs, and historical records.',
                'description': (
                    'The **NESD Archive** is a structured web archive built to house and organize '
                    'companion records for the NESD online series.\n\n'
                    '### Core Archive Structure\n'
                    '- **Dossiers & Pages** — Modular documents composed of structured content blocks, footnotes, and revision history.\n'
                    '- **Field Sites & Coordinating Bodies** — Indexed locations and institutional entries.\n'
                    '- **Researchers** — Personnel profiles linked across archival entries.\n'
                    '- **Historical Excerpts & Log Entries** — Chronological records and primary excerpts.\n'
                    '- **Access Accounts** — Controlled visibility and account-based access management.\n'
                ),
                'version': 'Archive',
                'platform': 'Web',
                'system_requirements': '',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-12-19',
                'meta_description': 'NESD Archive — companion dossier and record archive for NESD.',
            },
        },
        {
            'slug': 'ant-game',
            'defaults': {
                'title': 'Underfoot — Ant Colony',
                'project_type': cat_games,
                'tagline': 'A flat 2D top-down ant-colony simulation with procedural Canvas graphics, excavation physics, and colony ecology.',
                'description': (
                    '**Underfoot — Ant Colony** (Ant Game) is a 2D top-down ant-colony simulation '
                    'that runs directly in a desktop browser using procedural Canvas graphics with no install or build step.\n\n'
                    '### Key Features\n'
                    '- **Colony & Reproduction** — Founding queen lays morph eggs with fixed caste rolls '
                    '(workers, minors, medias, soldiers, majors, and supermajors) and visible development bars.\n'
                    '- **Fine-Terrain Excavation** — Hex-brush digging (1-, 7-, or 19-hex brushes) with physical dirt conservation: '
                    'workers haul every removed hex to dirt holes or spoilroom floors and never delete material.\n'
                    '- **Ecology & World** — Tessellating flat-top axial hexagons, conservative water flooding, abandoned tunnels, '
                    'natural cavities, glowing surface shafts, creatures (worms, grubs, beetles), and neighboring colonies.\n'
                    '- **Combat, Harvesting & Evolution** — Direct attack and harvest orders, food-based healing, and passive '
                    'Evolution Points used to unlock biological traits affecting digging, movement, defense, combat, and sensory range.\n'
                    '- **Controls & Persistence** — Pause, variable speed (1×, 2×, 4×), zoom/pan camera, and local Save/Load directly in the browser.\n'
                ),
                'version': 'Prototype',
                'platform': 'Web Browser (Desktop)',
                'system_requirements': 'Modern desktop web browser',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-10-30',
                'meta_description': 'Underfoot — Ant Colony, a 2D browser-based ant-colony simulation.',
            },
        },
        {
            'slug': 'hud',
            'defaults': {
                'title': 'H.U.D. (Honed User Directory)',
                'project_type': cat_tools,
                'tagline': 'A private local operating system and command center featuring project management, theme creation, yt-dlp tools, live AI, and NIX.',
                'description': (
                    '**H.U.D. (Honed User Directory)** is a private, standalone cyberpunk-themed '
                    'operating system and local command center built for organizing workspaces, media, and ideas.\n\n'
                    '### Core Capabilities\n'
                    '- **Built-in `yt-dlp` YouTube Download Features** — Integrated media downloading directly inside the local interface.\n'
                    '- **Project Manager** — Steam-style hero stage, directory inspection, task matrices, and workspace organization.\n'
                    '- **Theme Creator** — Customizable cyberdeck visual styling and theme controls.\n'
                    '- **Live AI Models & NIX** — Live AI models integrated to work alongside you in organizing projects, '
                    'featuring the original character **NIX**.\n'
                    '- **Knowledge Constellation & Editor** — In-HUD live Markdown/document editor and automated `[[WikiLink]]` '
                    'knowledge graph linking notes and projects together.\n'
                    '\n*Private internal project — not publicly distributed.*\n'
                ),
                'version': 'Private Build',
                'platform': 'Local / Private OS',
                'system_requirements': 'Python 3.10+ (local environment)',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-10-30',
                'meta_description': 'H.U.D. — a private local operating system with project management, yt-dlp, theme creation, live AI, and NIX.',
            },
        },
        {
            'slug': 'tactical-deck-architect',
            'defaults': {
                'title': 'Tactical Deck Architect',
                'project_type': cat_games,
                'tagline': 'A tactical deck architect and philosophy card game with a 2.5D interactive board and epistemology mechanics.',
                'description': (
                    '**Tactical Deck Architect** is a philosophy-driven tactical card game and deck-building prototype '
                    'featuring a 2.5D interactive board and epistemology-inspired mechanics.\n\n'
                    '### Overview\n'
                    '- **Genre** — Tactical deck builder / philosophy card game.\n'
                    '- **Core Concept** — Interactive 2.5D board gameplay built around epistemic and argumentative mechanics.\n'
                    '- **Status** — Archived prototype; currently under consideration for a ground-up rebuild.\n'
                ),
                'version': 'Prototype',
                'platform': 'Web / Prototype',
                'system_requirements': '',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-08-20',
                'meta_description': 'Tactical Deck Architect — a tactical philosophy card game with a 2.5D interactive board.',
            },
        },
        {
            'slug': 'enmity',
            'defaults': {
                'title': 'Enmity',
                'project_type': cat_novels,
                'tagline': 'My primary novel currently in progress. Visit the official site at enmitynovel.com.',
                'description': (
                    '**Enmity** is my main novel currently in development.\n\n'
                    '### Official Site\n'
                    '- [Visit enmitynovel.com →](https://enmitynovel.com/)\n'
                ),
                'version': 'In Progress',
                'platform': 'Novel / Web',
                'system_requirements': '',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-12-19',
                'meta_description': 'Enmity — the main novel in progress by HudIsThinking. Official site: enmitynovel.com.',
            },
        },
        {
            'slug': 'arch-monochrome-shell',
            'defaults': {
                'title': 'Arch Linux Monochrome Shell & Wallpapers',
                'project_type': cat_tools,
                'tagline': 'Custom Hyprland and Quickshell monochrome desktop environment with animated wallpapers, event-driven audio, and GTK control utilities.',
                'description': (
                    'A custom **Arch Linux** monochrome desktop suite built for **Hyprland** and **Quickshell**, '
                    'combining interactive Wayland wallpapers, custom login/startup sequences, event-driven audio, '
                    'and native GTK/C utilities.\n\n'
                    '### Included Components\n'
                    '- **Quickshell Animated Wallpapers (`quickshell/`)** — Multiple monochrome wallpaper modes '
                    '(Painted Gold, No More / Head Rip, Sprites, and an interactive Snow/Void wallpaper with trial words '
                    'and sprite minigame elements), plus custom monochrome login and startup screens.\n'
                    '- **Unified Theme & Audio Controllers (`bin/`)** — Preset switchers (`theme-switch`, `theme-wallpaper`, '
                    '`theme-lock`, `theme-startup`), `monochrome-bgm` (listens on Hyprland IPC `socket2` to play/pause '
                    'per-preset desktop music with 0% idle CPU when covered), and `mono-anim-sfx` (independent animation SFX '
                    'player via `mpv` that stays silent over fullscreen/covered windows).\n'
                    '- **Native GTK / C Utilities (`src/`)** — `bg-control.c` (preset/music/volume panel), '
                    '`desktop-icons.c`, `taskbar-sparks.c`, and shared monochrome styling (`theme_css.h`).\n'
                ),
                'version': 'Custom Setup',
                'platform': 'Arch Linux (Hyprland / Wayland)',
                'system_requirements': 'Arch Linux, Hyprland, Quickshell, mpv, GTK',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-12-17',
                'meta_description': 'Custom Arch Linux Hyprland & Quickshell monochrome wallpapers, startup/login screens, and utilities.',
            },
        },
        {
            'slug': 'argument-board-app',
            'defaults': {
                'title': "The Detective's Belief Board",
                'project_type': cat_archives,
                'tagline': 'An interactive argument and belief visualization corkboard app for mapping philosophical claims and connections.',
                'description': (
                    "**The Detective's Belief Board** (Argument Board App) is an interactive web application "
                    'for visualizing arguments, claims, and belief networks on a digital corkboard.\n\n'
                    '### Overview\n'
                    '- **Immersive Corkboard Interface** — Textured corkboard canvas with auto-fading, hover-activated '
                    'collapsible toolbars for full visual immersion.\n'
                    '- **Argument Mapping** — Organize philosophical propositions, supporting premises, and relationships '
                    'with shareable/exportable board data (JSON).\n'
                    '- **Built With** — React, TypeScript, Vite, Tailwind CSS, and `lz-string` compression.\n'
                ),
                'version': '0.1.0',
                'platform': 'Web Browser',
                'system_requirements': 'Modern web browser',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-10-30',
                'meta_description': "The Detective's Belief Board — interactive argument and belief visualization app.",
            },
        },
        {
            'slug': 'interactive-writer',
            'defaults': {
                'title': 'Interactive Writer',
                'project_type': cat_tools,
                'tagline': 'A zero-dependency local dark-theme writing app with tactile keystroke sounds, flow combos, roguelike perks, themes, sprints, and analytics.',
                'description': (
                    '**Interactive Writer** is a lightweight, zero-dependency local dark-theme writing app '
                    'built for writing momentum and tactile feedback.\n\n'
                    '### Features\n'
                    '- **Local Markdown Library** — Projects, folders, and `.md` notes with drag-and-drop organization, '
                    'quick switcher (`Ctrl+P`), and live Markdown preview (`Ctrl+E`).\n'
                    '- **Tactile Keystroke Sounds** — 11 real recorded switch and typewriter sound packs played via Web Audio API with zero latency.\n'
                    '- **Combo / Flow Meter** — Builds as you type, shifts accent colors, and gently drains when paused.\n'
                    '- **XP, Levels & Roguelike Perks** — Exponential progression with weighted rarity 3-choice upgrades, '
                    'coin overflow compensation, and Lv 50+ Cap Breakers.\n'
                    '- **Coin Shop** — 16 themes, 11 canvas milestone FX, 12 backdrops (including *Astral Sky*), '
                    '16 fonts, 16 titles, and 6 active boosts across 6 rarity tiers.\n'
                    '- **Anti-Paste Reward Gating** — Copy/paste works normally for editing but grants 0 XP, coins, combo, or sprint credit.\n'
                    '- **Sprints, Calendar & Analytics** — Timed and word-target sprints with ghost PBs, monthly streak calendar, '
                    'Top 25 words with omit list, and per-word/note word targets.\n'
                    '- **Music, Ambience & Test Mode** — Local folder playlist player, 18 curated ambience categories, '
                    'and an isolated sandbox mode.\n'
                ),
                'version': 'Local Build',
                'platform': 'Local Web App (Linux / Cross-platform)',
                'system_requirements': 'Python 3 and a modern web browser',
                'download_url': '',
                'github_url': '',
                'show_download_button': False,
                'is_published': True,
                'release_date': '2026-12-19',
                'meta_description': 'Interactive Writer — a zero-dependency local dark-theme writing app with tactile sounds, XP, perks, sprints, and analytics.',
            },
        },
    ]

    for entry in projects:
        obj, created = Project.objects.get_or_create(
            slug=entry['slug'],
            defaults=entry['defaults'],
        )
        print(f"Project: {obj.title} (slug={obj.slug}, created={created})")

    print("--- PROJECTS SEED COMPLETE ---")


if __name__ == '__main__':
    seed()
