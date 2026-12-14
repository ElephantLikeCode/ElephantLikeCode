<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./harbour.png?v=2">
  <img width="100%" src="./night-shift.gif?v=2" alt="Shenghe Sun · ElephantLikeCode — a pixel elephant coding between Macau and Singapore.">
</picture>

<p align="center">
  Hi, I’m <strong>Shenghe (大象)</strong>. I’m into AI, CTFs, and making pixels move with Python.<br>
  <a href="https://github.com/ElephantLikeCode/blog2">Blog source</a> &nbsp;·&nbsp;
  <a href="https://100elephants.top/">Website</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./tool-walk.png">
  <img width="100%" src="./tool-walk.gif" alt="Pixel elephant walking past Python, TypeScript, React, Node.js, Docker and SQLite.">
</picture>

<p align="center">
  <a href="https://github.com/ElephantLikeCode/ElephantLikeCode/blob/main/harbour.py"><code>harbour.py</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/ElephantLikeCode/ElephantLikeCode/blob/main/tool_walk.py"><code>tool_walk.py</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/ElephantLikeCode/ElephantLikeCode/commits/main/"><img align="absmiddle" src="https://img.shields.io/github/last-commit/ElephantLikeCode/ElephantLikeCode?style=flat-square&amp;label=last%20commit&amp;labelColor=292241&amp;color=68eaca" alt="Profile repository commit history"></a>
</p>

<details>
<summary>🐘 How does the elephant walk?</summary>

The elephant moves four pixels per frame. As it approaches each icon, the distance between them determines how high the icon jumps. At the edge of the screen, the elephant wraps around to the left.

To render both loops, clone <a href="https://github.com/ElephantLikeCode/ElephantLikeCode">this repository</a> and run these commands from its root with Python 3.10 or later.

```sh
python -m pip install "Pillow>=10.1" numpy
python harbour.py
python tool_walk.py
```

The GIFs and still images appear in `build/`. To change the text on the skyline, edit `PROMPTS` in `harbour.py`.

</details>
