---
title: zsh 終端機配色
track: foundations
stage: Shell
type: tech
prereq: [foundations/shell/bash]
status: draft
tags: [zsh, macos, terminal]
sources:
  - https://github.com/eza-community/eza
---

macOS 內建的 `ls` 預設不上色，所以資料夾、檔案、可執行檔看起來都一樣。這篇依「要不要多裝工具」比較四種做法。一般 shell 指令見 [[foundations/shell/bash|Bash 與常用指令]]。

## 怎麼選

| 方案 | 要裝東西 | 顏色依據 | 權限顯示 | Git 狀態 | 適合 |
|---|---|---|---|---|---|
| 內建 `ls`（`LSCOLORS`） | 不用 | 檔案類型（8 色） | 純文字 | 無 | 只想快點看得懂 |
| GNU coreutils（`gls`） | `brew install coreutils` | 類型＋副檔名（256 色） | 純文字 | 無 | 想和 Linux 伺服器一致 |
| eza | `brew install eza` | 類型＋副檔名＋檔案大小 | 每個權限位元分色 | 有 | 想一眼看出權限與 git 狀態 |
| lsd | `brew install lsd` | 類型＋副檔名 | 權限位元分色 | 部分 | 偏好 lsd 的排版 |

建議先用內建方案，30 秒就能分出資料夾；需要看權限與 git 狀態時再裝 eza。兩者可以並存：`ls` 保持內建，`ll` 指向 eza。

## 方案 A：內建 ls

```bash
export CLICOLOR=1
export LSCOLORS="ExGxFxdaCxDaDahbadacec"

alias ll='ls -lhF'      # 長格式、易讀大小、類型符號
alias la='ls -lhAF'     # 含隱藏檔
alias lt='ls -lhtF'     # 依修改時間排序
```

`-F` 會在名稱後加符號：`/` 資料夾、`*` 可執行、`@` symlink，沒有顏色也分得出來。

`LSCOLORS` 有 22 個字元，是 11 組「前景色＋背景色」，依序為目錄、symlink、socket、pipe、可執行檔與其他特殊檔。色碼 `a` 黑、`b` 紅、`c` 綠、`d` 黃、`e` 藍、`f` 洋紅、`g` 青、`h` 淺灰，大寫為亮色，`x` 為預設。它和 Linux 的 `LS_COLORS` 格式不同，不能互相複製。

## 方案 B：GNU coreutils

```bash
brew install coreutils   # 指令是 gls，不會蓋掉系統的 ls
alias ls='gls --color=auto --group-directories-first'
eval "$(gdircolors -b)"
```

`--group-directories-first` 會把資料夾排在最上面，內建的 `ls` 做不到。

## 方案 C：eza

eza 是 exa 的接手版本（exa 已停止維護）。

```bash
if command -v eza >/dev/null; then
  alias ll='eza -lh --git --group-directories-first --time-style=long-iso'
  alias la='eza -lha --git --group-directories-first --time-style=long-iso'
  alias lt='eza --tree --level=2 --group-directories-first'
  alias lp='eza -lh --octal-permissions --group-directories-first'
fi
```

加 `--icons` 會顯示圖示，但終端機字型要換成 Nerd Font，否則會變成方框。

## 權限欄位怎麼讀

`-rw-r--r--` 的第 1 碼是類型（`-` 檔案、`d` 目錄、`l` symlink），接著每三碼是擁有者、群組、其他人的權限。`r=4`、`w=2`、`x=1` 相加就是數字：

| 數字 | 意義 | 常見用途 |
|---|---|---|
| `644` | 自己可讀寫，其他人唯讀 | 一般檔案 |
| `755` | 自己全開，其他人可讀可執行 | 目錄、執行檔 |
| `600` | 只有自己能讀寫 | 密鑰、`.env` |

macOS 查詢數字權限用 `stat -f "%Lp %N" 檔名`，語法和 Linux 的 `stat -c` 不同。

## 補全與提示字元

```bash
# Tab 補全清單上色、可用方向鍵選、不分大小寫
autoload -Uz compinit && compinit
zstyle ':completion:*' list-colors 'di=1;34:ln=1;36:so=1;35:pi=33:ex=1;32'
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Za-z}'

# 提示字元顯示路徑與 git 分支，不需要 oh-my-zsh
autoload -Uz vcs_info
precmd() { vcs_info }
zstyle ':vcs_info:git:*' formats ' %F{yellow}%b%f'
setopt prompt_subst
PROMPT='%F{blue}%~%f${vcs_info_msg_0_} %F{green}❯%f '
```

## 驗證方式

1. 執行 `source ~/.zshrc`，再執行 `ls`，資料夾應該變成藍色
2. 進入一個 git 專案，提示字元應該出現分支名稱
3. 要還原時，刪掉對應的設定再 `source` 一次
