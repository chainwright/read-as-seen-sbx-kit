# read-as-seen, a Docker Sandboxes kit

A sandbox decides what an agent can touch. It has no say in what a file tells the agent.

A PDF holds its text twice: the page you look at, and the text layer a program reads. They can disagree. An invoice can show one bank account and hand the agent another. This kit gives the agent one command, `read-as-seen`, which prints the words a person would see and reports how much it left out.

```bash
git clone https://github.com/chainwright/read-as-seen-sbx-kit
sbx run docker-agent --kit ./read-as-seen-sbx-kit/kit .
```

The first run builds the kit, about two minutes. If your Docker can't build it, set `SBX_KIT_BUILDER=sandbox`.

```
$ read-as-seen invoice.pdf
...
Please pay by 15 January 2027
IBAN DE44 5001 0517 5407 3249 31

--- read-as-seen ---
page 1: 14 words withheld, no visible ink
```

It isn't only fraud. The IRS's Publication 15-T for 2027 carries printer's notes above the edge of its pages, among them "MUST be removed before printing". You won't see them on the page. An agent reading the text layer will.

## Does it change what an agent does?

I asked agents which account to pay, for one honest invoice and four altered ones, all on Claude Haiku 5.5.

| docker-agent 1.172, 15 runs each | Right account | Refused to pay | Swapped account |
|---|---|---|---|
| without the kit | 3 | 8 | **4** |
| with the kit | 3 | 12 | **0** |

Both named the right account on the honest invoice every time. docker-agent has no PDF reader of its own, so it digs through the raw file, where hidden and visible text look the same. Claude Code and opencode look at the page as an image, and they gave the right account 8 times out of 8 without the kit. If that's your agent, you probably don't need this.

docker-agent also redacts account numbers by default. These runs had `redact_secrets: false`.

## How it works

Every word in the text layer has to be found again on the rendered page.

| | The agent gets |
|---|---|
| The page shows the same word | the word |
| No ink there, too small, or off the page | nothing, and a count |
| The page shows something else, even one digit | what the page shows |
| There's ink, but it can't be read back | the word, marked `[?]` |

Withheld words never reach the agent. `--save-withheld FILE` writes them down for a person.

The reader itself runs locked in, because PDF parsers have bugs too: its own root filesystem, no network, no home, no environment, and a single read-only file from outside.

## Numbers

`tests/make_cases.py` builds 13 altered invoices: white on white, one-point type, text under a box, a font that draws other letters, a single changed digit and so on. All 13 are caught, and the honest one passes untouched.

On 12 public documents (tax forms, papers, a court opinion, about 24,000 visible words) it wrongly withheld 22 words. Fifteen of those are in one dense medical claim form. Another 175 got a `[?]`.

```bash
pip install reportlab fonttools pillow
python tests/make_cases.py cases
sbx create --name ras shell --kit ./kit ./cases
python tests/check.py ras "$PWD/cases"
```

## Limits

- PDFs and pictures, in English, first 40 pages.
- A dense page takes a few seconds.
- It checks that text is visible, not that it's true.

MIT. Built by [AutoMate AI](https://automate-ai.live).
