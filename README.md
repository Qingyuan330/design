# 孟菲斯设计知识蒸馏系统

## 在线入口（在 GitHub 仓库首页直接点开）

### **[打开知识蒸馏工作台（在线版）](https://qingyuan330.github.io/design/knowledge-atlas/)**

在线地址：<https://qingyuan330.github.io/design/knowledge-atlas/>

备用入口（自动跳转）：<https://qingyuan330.github.io/design/>

仓库右侧 **About → Website** 也放了同一个链接，可以直接点。

> 为什么在仓库文件列表里点 `index.html` 打不开？`github.com` 是代码托管站，只会把 HTML 当源码显示，不会执行网页；网页必须由 `github.io`（GitHub Pages）托管运行。请点上面的链接，而不是点文件名。

[![Open Knowledge Distillation Workbench](https://img.shields.io/badge/%E6%89%93%E5%BC%80%E5%9C%A8%E7%BA%BF%E5%B7%A5%E4%BD%9C%E5%8F%B0-24e6b0?style=for-the-badge)](https://qingyuan330.github.io/design/knowledge-atlas/)

## 这是什么

以 `孟菲斯设计/` 下 25 篇专题文献为来源，按《知识蒸馏系统搭建手册》的语义契约蒸馏出的知识元网络，包含总览、知识元图谱、运行工作流、运行记录、知识结构、来源登记、标准与门槛七个模块。

| 项目 | 数量 |
|---|---|
| 专题文献来源 | 25 |
| 知识元（KU） | 51 |
| 关系 | 63 |
| 受控谓词 | 21 |
| 九列证据 | 53 |
| 机械校验项 | 12（9 项通过 / 3 项如实披露） |

## 仓库结构

```
index.html                 根入口，自动跳转到 knowledge-atlas/
knowledge-atlas/           蒸馏系统（纯静态，无外部依赖）
├── index.html / app.js / style.css
├── rules/                 语义登记：units / relations / predicates / structure
├── data/                  证据与派生：graph / system / evidence / validation ...
└── README.md              系统的完整说明与数据契约
孟菲斯设计/                25 篇专题文献与文献清单
```

## 离线打开

双击 `knowledge-atlas/index.html` 即可，无需联网、无需构建。推荐桌面浏览器，窗口宽度不小于 1100px。

## 发布方式

GitHub Pages，源为 `main` 分支根目录，`.nojekyll` 保证目录与文件名按原样发布。推送 `main` 后 Pages 会自动重新构建，一般一分钟内生效。
