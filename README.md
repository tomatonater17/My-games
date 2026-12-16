# My Games

Home base for all of my Roblox games: code, design notes, and plans.

## Games

| Game | Status | Folder |
|---|---|---|
| **Throw a Sign** | Main focus, closest to finished | [throw-a-sign](throw-a-sign/) |
| Catch & Cash | Paused | [catch-and-cash](catch-and-cash/) |
| Junk Fisher | Paused | [junk-fisher](junk-fisher/) |
| Lasso a Tornado! | Idea / planning | [lasso-a-tornado](lasso-a-tornado/) |
| Steal From the Cart | Paused | [steal-from-the-cart](steal-from-the-cart/) |
| Throw a Key | Paused | [throw-a-key](throw-a-key/) |
| Steam game | Idea | [steam-game](steam-game/) |

## Shorts

Animated TikToks / YouTube Shorts, made with code: [shorts](shorts/) (episodes, the blocky character kit, the coded-3D pet home style).

## The team

- **Me**: director. I playtest, decide what's fun, and have the final say.
- **Claude**: builder. Writes scripts, builds systems and part-built assets, keeps this repo organized.
- **ChatGPT**: reviewer. Pokes holes in designs and reviews changes.

Shared plan for Throw a Sign: the "Throw a Sign – Team Board" Google Doc (see [throw-a-sign/design/team-board.md](throw-a-sign/design/team-board.md)).

## How each game folder is laid out

```
game-name/
  README.md     what the game is, current status
  design/       plans, notes, balance, ideas
  src/          scripts, synced from Roblox Studio with Rojo
  places/       backup copies of the .rbxl place file
```

Scripts live as normal files and are synced into Studio with [Rojo](https://rojo.space). The 3D builds stay in the place file, which gets backed up to `places/` now and then.
