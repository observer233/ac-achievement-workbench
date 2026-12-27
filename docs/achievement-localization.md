# Achievement requirement localization / 成就要求中文化

- 在中文模式中，成就名称使用 Steam 官方简体名称、官方繁体名称或原始英文名称；不为没有中文名称的成就创造中文名字。
- 成就要求优先使用官方简体文本，其次将繁体官方文本转为简体；缺少官方中文时查询附带的人工翻译。英文模式显示原始英文。
- 本机 Steam schema 可直接读取；没有安装游戏也可以点击主界面「在线获取 Steam 列表」更新该游戏，或点击顶部「更新全部成就要求」一次查询所有支持的作品。公开查询只发送 AppID 和语言；结果保存至本地用户数据目录，不上传任何存档/账号信息。
- 点击某条成就即可查看中文要求，搜索框支持名称、内部编号及中文要求。Steam 模式中，要求和权限提示分开显示。
- 已从本机公开 schema 核对四部作品的 277 项要求：启示录 48、黑旗 60、英灵殿 94、影 75。另有刺客信条 III（原版）、解放 HD、自由呐喊、编年史：中国/印度/俄罗斯的 139 项人工中文要求，按 AppID 和官方英文标题关联。后六部依赖在线或本机元数据来获得准确的内部编号；未推断编号或伪造成就。若某项要求尚无可靠中文，界面明确提示并保留原文以便补充。

## EN

English titles stay unchanged when Steam provides no Chinese name. Requirements prefer official Simplified Chinese, Simplified conversion of official Traditional Chinese, then curated translations. The public Steam catalog endpoint supplies IDs and official display metadata; no Steam API key or account is sent. Use **Refresh all requirements** to cache all supported games, or refresh a selected game. Both views keep achievement requirements separate from write permissions. Unknown translations are explicitly indicated, never invented from API indexes.

Sources: Steam local public achievement schemas; [Steam Community public achievements](https://steamcommunity.com/achievements/208480), [Liberation HD](https://steamcommunity.com/achievements/260210), [Freedom Cry](https://steamcommunity.com/achievements/277590), [Chronicles China](https://steamcommunity.com/achievements/354380), [India](https://steamcommunity.com/achievements/359610), [Russia](https://steamcommunity.com/achievements/359600), [Exophase AC III Steam list](https://www.exophase.com/game/assassin-s-creed-iii-steam/achievements/). Additional requirements are independently written Simplified Chinese paraphrases. The publisher owns game names and official metadata; the project license covers the project's own code and translations, not publisher content. No account data is included.

The online query endpoint was individually verified, but bulk live data collection was interrupted in the development environment. Full-series offline coverage has not been independently verified. Run a public catalog refresh in the application to fill remaining games.
