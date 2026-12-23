# Adapted components

The local skill uses the following revisions. No upstream installer, login flow, third-party agent, credential discovery or remote renderer is included.

- [last30days-skill](https://github.com/mvanhorn/last30days-skill/tree/827d1080b3dfde26158dc8705176d3dfbef8061c/skills/last30days/scripts/lib) informed the bounded YouTube query, date handling and separate coverage reporting. The title comparison adapts the hybrid token and character trigram similarity from dedupe.py. It flags a pair for inspection across sources and leaves both visible.
- [memegen-skill](https://github.com/ArtemioPadilla/memegen-skill/tree/bf9021200da81362cc0b00db739da01eb5a22b93) supplies the structural reference. The local index retains the first record per ID from references/templates-complete.md. 210 rows give 207 IDs. It excludes sample captions and image assets. The Imgflip reader adapts scripts/imgflip-trending.py to preserve original page links and skip images.
- [MemeDoc](https://github.com/AndreaBozzo/memedoc/tree/786392e34b1676bf46dd956cc563e3fee9fbfa4c) was read for background. Its archived scraper and database are absent. This skill groups links and can accept a human-verified moment ID. It does not infer matching video frames from titles.

The licenses below cover the source and reference data. Source footage, music and template artwork each require separate consideration.

## last30days-skill

MIT License

Copyright (c) 2026 Matt Van Horn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## memegen-skill

MIT License

Copyright (c) 2026 Artemio Padilla

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
