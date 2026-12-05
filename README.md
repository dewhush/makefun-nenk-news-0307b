# Today's News in One Image — Sunday 6 December 2026

Entry for [make.fun bounty: Today's News in One Image](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).

![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)

One program writes one 1024x1024 PNG newspaper front page summing up Sunday 6 December 2026: a Bitcoin lead story with daily-close chart plus six sourced stories (Pakistan, China, Middle East, United States, Climate, Economy), each naming its source and date.

## Run

```sh
node main.ts
# writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output)
```

`render.py` (Pillow, DejaVu fonts) renders `entry.png` deterministically; `main.ts` copies it to the output directory (stdlib only).

## License

MIT
