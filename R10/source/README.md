# 重绘 R10

依赖 Python 3.11 以上、Shapely 2.1 以上和命令行程序 Inkscape。使用 Noto Sans CJK SC 与 Noto Serif CJK SC 字体。脚本读取本仓库的 `06_数据与脚本/A1_v01/site.json`。重绘前如已修改现有图件，请先另存。

在仓库根目录执行下列命令，可先将三张分析图输出至独立校核目录。

```sh
mkdir -p R10/check
cd R10/check
python3 ../source/draw.py
python3 ../source/plan.py
python3 ../source/detail.py
```

- `scheme.py` 记录拆改留集合、拟开口、院落检验点和短廊范围。`calc.py` 中的线为建议步行路线。`test.py` 提供平面几何比较，数值不等同现场测绘。
- 核对通过后再用新图更新 `R10/figures`。如需更新题名样张，核对 `R10/展板题名与设计说明.md` 的前两行及“设计说明”段，执行 `python3 ../source/cover.py`。该脚本从 `figures/02-plan.svg` 取首层图，覆盖 `R10/00-cover.svg` 和同名 PNG。长文有改动时请复核行数。
- R8 和 R9 仅在 process 目录保留历史比较图，不由本目录重绘。
