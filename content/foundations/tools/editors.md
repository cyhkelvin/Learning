---
title: 編輯器與 Notebook
track: foundations
stage: 開發工具
type: tech
prereq: []
status: learning
tags: [vim, vscode, jupyter]
sources: []
---

## Vim

### shortcut
 - V (select) -> zf (first define area to be zipped) -> zo (open zipped lines) -> zc (close zipped lines)
 - ctrl + v (mutli-adjacent-line select) -> shift i (insert) -> esc (close insert mode and insert words in all selected lines)
 - v (select) -> y (copy) -> d (cut) -> p (paste)

### command
 - :set mouse=a 命令、輸入、導航都啟用滑鼠的使用

### package
 - manually install package [ref](https://danishpraka.sh/2018/06/09/vim-plugin-install.html)

### vimrc setting
```
write infomation in vimrc (set runtime path and source plugin file)
:set rtp+=~/.vim/plugins/vimport
:source ~/vim/plugins/vimport/plugins/vimport.vim
```
 - use personal vimrc  `vim -u vimrc_personal <text file>`
 - automatically start package from start: write `autocmd vimenter * NERDTree` in vimrc

## VS Code

- `ctrl+shift+v`：預覽 Markdown
- `ctrl+shift+p`：開啟指令面板
- [VS Code 擴充套件介紹（iT 邦幫忙系列文）](https://ithelp.ithome.com.tw/2020-12th-ironman/articles/3815?sc=iThomeR)

## Jupyter 與 Colab

- jupyterlab 切視窗: ctrl+shift+\[(切到左方分頁)或\](切到右方分頁)
- jupyternote cell m for markdown, y for code, esc for escape
- [Google Colab 官方入門 notebook](https://colab.research.google.com/notebooks/welcome.ipynb?hl=zh-TW)

Python 環境的建立方式見 [[foundations/tools/conda|Conda]]。
