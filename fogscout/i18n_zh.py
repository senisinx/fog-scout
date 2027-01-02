"""Simplified Chinese texts (1.47): the German text of the code is the key, as in i18n_en.EN – a text missing here
shows in English (i18n.table). Made from the English texts; tests/test_i18n.py checks keys and placeholders."""
T = {
    'Alle Regionen dieses Kontinents auswählen oder abwählen': '选择或取消选择该大洲的所有区域',
    'wird erlaubt': '将允许',
    'wird gesperrt': '将屏蔽',
    'erlaubt': '已允许',
    'Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\nKurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden.':
        'Fog Scout 已在运行，但没有响应（或正在关闭）。\n\n请稍等片刻后重新启动。如果仍然无效：在任务管理器的“详细信息”中结束“{exe}”（Fog Scout）。',
    'Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\nIm Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu starten.':
        'Fog Scout 无法重新启动：旧的副本仍在后台运行。\n\n请在任务管理器的“详细信息”中结束“{exe}”（Fog Scout），然后重新启动程序。',
    'Start fehlgeschlagen:':
        '启动失败：',
    'Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt unverändert.':
        '到目前为止，Fog Scout 是通过 start.bat 使用的：\n{folder}\n\n要将设置、对局、比赛数据、备份和自己的地图图片转移到已安装的版本吗？旧文件夹保持不变。',
    'Übernahme fehlgeschlagen: {error}':
        '转移失败：{error}',
    'Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv.':
        '不是 Windows：窗口查找、快捷键和点击穿透仅在 Windows 上可用。',
    'Bereit. {n} Maps geladen, Spielsprachen: {langs}.':
        '就绪。已加载 {n} 张地图，游戏语言：{langs}。',
    'Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik im Spiel sind ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite Overlay.':
        '屏幕 {w}×{h} 在游戏画面两侧没有黑边：游戏中的系统数值、“今日”和音乐已关闭（否则会遮挡游戏画面）。可在“悬浮窗”页面中开启。',
    'Automatisch (Windows-Sprache)':
        '自动（Windows 语言）',
    'Erkennung':
        '识别',
    'Overlay':
        '悬浮窗',
    'System':
        '系统',
    'Fehler':
        '错误',
    'automatisch':
        '自动',
    'oben links':
        '左上',
    'oben rechts':
        '右上',
    'unten links':
        '左下',
    'unten rechts':
        '右下',
    'eigene Position':
        '自定义位置',
    'Karte ein/aus':
        '地图开/关',
    'Layout-Variante':
        '布局变体',
    'Bildschirm scannen':
        '扫描屏幕',
    'Vorherige Map':
        '上一张地图',
    'Nächste Map':
        '下一张地图',
    'Grösser':
        '放大',
    'Kleiner':
        '缩小',
    'Mit Maus verschieben':
        '用鼠标移动',
    'Noch keine Map':
        '尚无地图',
    'Karte ausblenden':
        '隐藏地图',
    'Karte einblenden':
        '显示地图',
    'Scannen':
        '扫描',
    'Overlay testen':
        '测试悬浮窗',
    'Test beenden':
        '结束测试',
    'Bild hinzufügen …':
        '添加图片…',
    'Zuordnen …':
        '分配…',
    'Server':
        '服务器',
    'Einstellungen':
        '设置',
    'Layout {n} von {total}':
        '布局 {n}/{total}',
    '(unsicher)':
        '（不确定）',
    'manuell gewählt':
        '手动选择',
    'per Scan gefunden':
        '通过扫描找到',
    'Letzte Runde: {time}':
        '上一局：{time}',
    'Unbekannte Map gelesen: „{text}“':
        '读取到未知地图：“{text}”',
    'Im Menü – Karte pausiert ({map})':
        '在菜单中，地图已暂停（{map}）',
    'Runde vorbei – wartet auf das nächste Match':
        '对局结束，等待下一场对局',
    'Karte ausgeblendet ({map})':
        '地图已隐藏（{map}）',
    'Wartet auf DBD':
        '正在等待 DBD',
    'DBD läuft – automatische Erkennung ist aus (Map von Hand wählen)':
        'DBD 正在运行，自动识别已关闭（请手动选择地图）',
    'Wartet auf das nächste Match':
        '正在等待下一场对局',
    'Simulation – wartet auf das Map-Banner':
        '模拟中，正在等待地图横幅',
    'Im Match: {map}':
        '对局中：{map}',
    'Karte eingeblendet':
        '地图已显示',
    'Kartenbild hinzufügen …':
        '添加地图图片…',
    'eigenes Bild für eine Map (Hintergrund wird entfernt)':
        '为地图使用你自己的图片（会去除背景）',
    'Eigene Bilder':
        '自己的图片',
    'Position':
        '位置',
    'Zurücksetzen':
        '重置',
    'Horizontal':
        '水平',
    'Vertikal':
        '垂直',
    'Fertig':
        '完成',
    '0 % = links/oben, 100 % = rechts/unten':
        '0 % = 左/上，100 % = 右/下',
    'Karte im schwarzen Rand halten':
        '将地图保持在黑边内',
    'Darstellung':
        '外观',
    'Grösse':
        '大小',
    'Karte im Overlay eingeblendet.':
        '地图显示在悬浮窗中。',
    'Karte im Overlay aus – es werden nur Timer, Ort und Ping angezeigt.':
        '悬浮窗中的地图已关闭，只显示计时器、位置和延迟。',
    'nichts anzuzeigen':
        '没有可显示的内容',
    'Für diese Map zurücksetzen':
        '重置此地图',
    'eigene Grösse {n} % (Hotkeys/Strg+Mausrad)':
        '自定义大小 {n} %（快捷键/Ctrl+滚轮）',
    'gedreht um {deg}°':
        '旋转 {deg}°',
    'Killer':
        '杀手',
    'Survivor':
        '幸存者',
    'Rolle':
        '角色',
    'Rolle: {role}':
        '角色：{role}',
    'Alle Rollen':
        '所有角色',
    'Custom Game':
        '自定义对局',
    'Custom Games':
        '自定义对局',
    'Farming':
        '刷分',
    'Stil':
        '样式',
    'Original':
        '原版',
    'Dunkel':
        '深色',
    'Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.':
        '带紫色地面的原版地图，在游戏中也同样适用。',
    'Klassisch':
        '经典',
    'Glas-Karten':
        '玻璃卡片',
    'Chips & Icons':
        '标签和图标',
    'Minimal Line':
        '极简线条',
    'SYSTEM':
        '系统',
    'Farming an/aus':
        '刷分开/关',
    'Farming-Runden':
        '刷分对局',
    'Runden ohne Crossplay als Farming zählen':
        '将关闭跨平台的对局计为刷分',
    'Alle Runden auf':
        '所有对局开启',
    'Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter „Letzte Runden“.':
        '刷分对局会计入统计，“隐藏刷分”可将其排除。Fog Scout 根据跨平台已关闭或所选区域来识别。单局可在“最近对局”中修改。',
    '{map} ({when}) zählt jetzt als Farming-Runde.':
        '{map}（{when}）现在计为刷分对局。',
    '{map} ({when}) zählt wieder als normale Runde.':
        '{map}（{when}）重新计为普通对局。',
    'Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.':
        '注意：根据设置，{region} 上的对局仍计为刷分。',
    'Crossplay war aus – die Runde zählt als Farming-Runde.':
        '跨平台已关闭，该对局计为刷分对局。',
    'Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt.':
        '跨平台已关闭，大厅看起来像自定义对局。一旦统计页面将其显示为公开比赛，该对局即计为刷分对局。',
    '{off} von {n} Blicken mit Kreuz':
        '{n} 次查看中有 {off} 次出现红叉',
    'letzter Blick':
        '最后一次查看',
    'Crossplay ist aus ({looks}) – die nächste Runde zählt als Farming-Runde.':
        '跨平台已关闭（{looks}），下一局计为刷分对局。',
    'Crossplay ist an ({looks}) – keine Farming-Runde.':
        '跨平台已开启（{looks}），不是刷分对局。',
    'Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ mit „Farming an/aus“ korrigierbar).':
        '识别为自定义对局，该对局不计为刷分（可在“最近对局”下用“刷分开/关”更正）。',
    'Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.':
        '此对局没有大厅（{why}），不计为刷分。',
    'Lobby zu alt':
        '大厅太旧',
    'Lobby nicht gesehen':
        '未看到大厅',
    'Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden zählen überall mit, bis „Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie immer. Runden auf der Farming-Region (Einstellungen → Match-Daten) bleiben Farming.':
        '将此对局计为刷分对局或重新计为普通对局。刷分对局处处计入，直到“隐藏刷分”将其排除；“刷分”选项卡始终列出它们。刷分区域（设置 → 比赛数据）上的对局保持为刷分。',
    'Farming ausblenden':
        '隐藏刷分',
    'An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, Aufnahmen und Clips draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere Runde. Der Reiter Statistik → Farming zeigt sie immer.':
        '开启：刷分对局（跨平台关闭、刷分区域、刷分伙伴）不计入统计、录像和片段，一个开关管三处。关闭：它们和其他对局一样计入。“统计 → 刷分”选项卡始终显示它们。',
    'Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), zählt die nächste Runde als Farming-Runde.':
        '如果大厅显示带红叉的地球图标（跨平台关闭），下一局计为刷分对局。',
    'Custom Game – keine Wartezeit.':
        '自定义对局，没有等待时间。',
    'Suche läuft: {time}':
        '匹配中：{time}',
    'Suche nach einem Match gestartet.':
        '开始匹配对局。',
    'Lobby verlassen – sie zählt für keine Runde.':
        '已离开大厅，不计入任何对局。',
    'Suche abgebrochen.':
        '匹配已取消。',
    'Lobby gefunden nach {time}{role}.':
        '{time} 后找到大厅{role}。',
    'Lobby gefunden{role}.':
        '已找到大厅{role}。',
    'Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit.':
        '大厅只短暂出现，角色和跨平台取自该处，没有等待时间。',
    'Wartezeit {time}':
        '等待了 {time}',
    '{n}× Aussetzer':
        '{n} 次断连',
    'Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).':
        '对局中的幸存者列表：以{role}身份游戏（与大厅中读取的不同）。',
    'Ergebnisbildschirm (zweiter Blick): gespielt als {role}.':
        '结算界面（第二次查看）：以{role}身份游戏。',
    'Ergebnisbildschirm: gespielt als {role}.':
        '结算界面：以{role}身份游戏。',
    'Wartezeit':
        '等待时间',
    'Regionen':
        '区域',
    'Markierte Runde:':
        '所选对局：',
    'Benachrichtigungen':
        '通知',
    'Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.':
        '{map} 上的对局未计入：未检测到其结束。',
    'Runde gespeichert, die vorher nicht geschrieben werden konnte.':
        '已保存先前无法写入的对局。',
    'Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder ein grösseres Ziel wählen.':
        '超出 {mb} MB 的限制：最多只能容纳 {limit} 秒，此片段有 {seconds} 秒——请剪短或选择更大的目标大小。',
    'Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer schneiden oder ein grösseres Ziel wählen.':
        '第二次尝试后文件仍大于 {mb} MB，未保存——请剪短或选择更大的目标大小。',
    '⚠ zu lang für {mb} MB (höchstens {limit} s)':
        '⚠ 超出 {mb} MB（最多 {limit} 秒）',
    'Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt vorher nach {folder}. Das Programm startet danach neu.':
        '用文件中的设置替换所有设置——包括你的各地图和杀手笔记、收藏和剪辑模板？会先把当前设置的副本保存到 {folder}。之后程序将重新启动。',
    'Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).':
        '无法备份设置——未导入任何内容（{error}）。',
    'Einstellungen vor dem Import gesichert: {name}':
        '导入前已备份设置：{name}',
    'settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre Fog Scout neu starten.':
        'settings.json 被另一个程序锁定——本次会话使用默认值且不保存任何内容，文件保持不变。锁定解除后请重新启动 Fog Scout。',
    'Einstellungen gesperrt':
        '设置被锁定',
    'Ein Projektstand von {when} wurde beim Speichern unterbrochen und nicht geöffnet. Der Stand davor liegt in den Sicherungen.':
        '{when} 的项目状态在保存时被中断，未打开。之前的状态在备份中。',
    'Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt.':
        '那里已经有一个项目文件——未恢复任何内容。',
    'Einstellungen exportieren …':
        '导出设置…',
    'Einstellungen importieren …':
        '导入设置…',
    'Einstellungen exportieren':
        '导出设置',
    'Einstellungen importieren':
        '导入设置',
    'Export fehlgeschlagen: {error}':
        '导出失败：{error}',
    'Einstellungen gesichert: {path}':
        '设置已保存：{path}',
    'Das ist keine Einstellungsdatei von Fog Scout ({error}).':
        '这不是 Fog Scout 设置文件（{error}）。',
    'Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.':
        '无法检查文件中的剪辑模板 – 保留现有模板。',
    'Einstellungen importiert aus {path}.':
        '已从 {path} 导入设置。',
    'Bitte das Programm jetzt neu starten.':
        '请立即重新启动程序。',
    'Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, eigene Map-Zuordnungen, Overlay, Regionen … Die Statistik (rounds.jsonl) gehört nicht dazu.':
        '将所有设置保存到文件中：快捷键、每张地图的大小和旋转、自己的地图分配、悬浮窗、区域…… 统计数据（rounds.jsonl）不包含在内。',
    'Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende Werte (ältere Sicherung) bekommen ihren Standard.':
        '加载导出的设置文件并重新启动程序。缺少的值（较旧的备份）使用默认值。',
    'Ton und Meldung, wenn eine Lobby gefunden wurde':
        '找到大厅时播放声音并通知',
    'Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist':
        '大厅倒计时即将结束且尚未按下 READY 时提醒我',
    'Nur wenn DBD nicht das aktive Fenster ist':
        '仅当 DBD 不是活动窗口时',
    'Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog Scout ein eigenes Fenster unten rechts – Windows blendet seine beim Spielen aus.':
        '未运行 Dead by Daylight 时，通知由 Windows 显示。游戏运行时，Fog Scout 会在右下角显示自己的窗口，因为 Windows 在游戏时会隐藏通知。',
    'Meldung testen':
        '测试通知',
    'Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.':
        '显示通知并播放声音，让你看到它出现的位置。',
    'Lobby gefunden':
        '已找到大厅',
    'nach {time}':
        '{time} 后',
    'READY drücken.':
        '请按 READY。',
    'Lobby startet gleich':
        '大厅即将开始',
    'Noch {n} s – READY ist noch nicht gedrückt.':
        '还剩 {n} 秒，尚未按下 READY。',
    'Lobby-Countdown läuft ab, READY ist noch nicht gedrückt.':
        '大厅倒计时即将结束，尚未按下 READY。',
    'Ø Ping':
        '平均延迟',
    'Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, wenn du während der Suche etwas anderes machst.':
        'DBD 一找到大厅就播放声音并显示 Windows 通知，方便你在匹配时做其他事情。',
    'Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.':
        '大厅倒计时低于 15 秒且你尚未按下 READY 时再次通知。',
    'Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.':
        'DBD 在前台时不通知，因为你自己能看到大厅。',
    'Bilanz der Sitzung zeigen, wenn DBD beendet wurde':
        '关闭 DBD 时显示本次游戏的数据',
    'Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.':
        '关闭 DBD 约 15 秒后：显示一条通知，包含本次游戏的对局数、游戏时长，以及（有比赛数据时）平均击杀、逃脱和血点。也会写入日志。',
    'Sitzung beendet':
        '本次游戏结束',
    '1 Runde':
        '1 局',
    '{bp} BP':
        '{bp} 血点',
    'Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)':
        '对局未获得血点（已达上限）时通知',
    'Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe wie davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der Runde sind verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.':
        'Fog Scout 会读取大厅右上角的血点余额。如果计入的对局结束后余额与之前相同，说明已达上限（通常为 500 万，领取档案奖励后更多），该局的血点就浪费了。DBD 在前台时也会有声音和通知；自定义对局不计入。',
    'Blutpunkte unverändert: {bp} vor und nach der Runde – das Cap ist erreicht, die Punkte dieser Runde sind verfallen.':
        '血点未变：对局前后均为 {bp}，已达上限，本局的血点已浪费。',
    'Blutpunkte-Cap erreicht':
        '已达血点上限',
    '{bp} BP vor und nach der Runde – im Blutnetz ausgeben, sonst bringt auch die nächste Runde nichts.':
        '对局前后均为 {bp} 血点。请在血网中花掉它们，否则下一局也将一无所获。',
    'Blutpunkte: +{gain} in dieser Runde, Stand {bp}.':
        '血点：本局 +{gain}，余额 {bp}。',
    'Blutpunkte: Stand {bp} nach der Runde, vorher {before}.':
        '血点：对局后余额 {bp}，之前为 {before}。',
    'BP-Stand':
        '血点余额',
    'Aussetzer':
        '卡顿',
    'Alles sichern (ZIP) …':
        '全部备份（ZIP）…',
    'Aus Sicherung wiederherstellen (ZIP) …':
        '从备份恢复（ZIP）…',
    'Aus Sicherung wiederherstellen':
        '从备份恢复',
    'Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. Die Einstellungen der Sicherung nur auf eigene Rückfrage.':
        '将“全部备份”生成的备份与你现有的数据合并：添加缺少的对局、比赛数据、地图图片和横幅，已有内容保持不变。会先显示将要添加的内容。备份中的设置会单独询问。',
    'Während einer Runde nicht möglich – nach dem Rundenende noch einmal.':
        '对局中无法执行，请在对局结束后重试。',
    'Das ist keine Sicherung von Fog Scout ({error}).':
        '这不是 Fog Scout 备份（{error}）。',
    '{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner':
        '{rounds} 局，{lost} 局未计入，{matches} 场比赛，{files} 个图片/横幅',
    'fehlende Angaben zu {n} Matches':
        '{n} 场比赛缺少的数据',
    'Alles aus der Sicherung ist schon da – nichts hinzuzufügen.':
        '备份中的所有内容都已存在，无需添加。',
    'Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher kommt eine Kopie der Runden und Match-Daten nach backup/.':
        '从备份中添加：{what}。已存在（保持不变）：{known}。对局和比赛数据会先复制一份到 backup/。',
    'Zusammenführen':
        '合并',
    'Wiederherstellen fehlgeschlagen: {error}':
        '恢复失败：{error}',
    'Aus der Sicherung hinzugefügt: {what}.':
        '已从备份中添加：{what}。',
    'Einstellungen der Sicherung nicht lesbar: {error}':
        '无法读取备份中的设置：{error}',
    'Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen.':
        '备份中也包含设置，采用它们将替换当前设置。',
    'Installation prüfen':
        '检查安装',
    'Prüft, ob alle Teile des Programms da sind und laufen.':
        '检查程序的所有部分是否齐全且能正常运行。',
    'Alles in Ordnung – {n} Prüfungen bestanden.':
        '一切正常 – 已通过 {n} 项检查。',
    'Fehler gefunden – Einzelheiten im Log.':
        '发现错误 – 详情见日志。',
    'Keine weiteren Einzelheiten.':
        '没有更多详细信息。',
    '{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.':
        '统计页面有 {n} 次未给出结果 – 不计入。',
    'Installation wird geprüft …':
        '正在检查安装…',
    'Installation prüfen – Fehler: {line}':
        '检查安装 – 失败：{line}',
    '{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup erneut ausführen) behebt fehlende Dateien meist.':
        '{total} 项检查中有 {n} 项失败，详见日志。重新安装（再次运行安装程序）通常能修复缺失的文件。',
    'Alle {n} Prüfungen bestanden: {names}.':
        '全部 {n} 项检查通过：{names}。',
    'Installation prüfen: {text}':
        '检查安装：{text}',
    'Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, Telemetrie aus, Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft als eigener Prozess, Ergebnis im Log.':
        '检查所有内容是否齐全且正常工作：程序文件、地图图片、库、所有模块、遥测已关闭、文字识别、ffmpeg、Qt，与每次构建时的自检相同。在独立进程中运行，结果写入日志。',
    'Alles sichern':
        '全部备份',
    'Gesichert: {n} Dateien in {path}':
        '已备份：{n} 个文件到 {path}',
    'Sichern fehlgeschlagen: {error}':
        '备份失败：{error}',
    'Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), eigene Kartenbilder und den Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für einen anderen PC. Aufnahmen und Logs bleiben draussen.':
        '将对局、比赛数据、设置（不含密码和本机专属值）、自己的地图图片和横幅语料库打包成一个 ZIP 文件，用于保存或在另一台电脑上使用。录像和日志不包含在内。',
    'Spielmodus':
        '游戏模式',
    'Eigener Charakter':
        '自己的人物',
    'Herkunft':
        '来源',
    'nur Match-Daten':
        '仅比赛数据',
    'Eigene Perks':
        '自己的技能',
    'JSON (für eigene Auswertungen)':
        'JSON（用于自行分析）',
    'Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für eigene Auswertungen (Python, Tabellen, jq).':
        '每个对局一个对象的列表，以列标题为键，用于自行分析（Python、表格、jq）。',
    'Rolle für {map} ({when}) auf {role} geändert.':
        '{map}（{when}）的角色已改为{role}。',
    'Rolle konnte nicht gespeichert werden: {error}':
        '无法保存角色：{error}',
    'Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).':
        '将此对局计为杀手对局（如果识别错误）。',
    'Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).':
        '将此对局计为幸存者对局（如果识别错误）。',
    'Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.':
        '将此对局计为自定义对局，之后它不计入等待时间。',
    'Noch keine Wartezeiten in dieser Auswahl.':
        '此筛选范围内还没有等待时间。',
    'nach Wochentag':
        '按星期',
    'nach Uhrzeit':
        '按时段',
    'nach Region':
        '按区域',
    'Wann/Wo':
        '时间/地点',
    'Ø Wartezeit':
        '平均等待',
    'Kürzeste':
        '最短',
    'Warten':
        '等待',
    'Uhr':
        '时',
    'Montag':
        '星期一',
    'Dienstag':
        '星期二',
    'Mittwoch':
        '星期三',
    'Donnerstag':
        '星期四',
    'Freitag':
        '星期五',
    'Samstag':
        '星期六',
    'Sonntag':
        '星期日',
    'Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm die Suche gesehen hat. Custom Games haben keine Wartezeit.':
        '从“CANCEL”（匹配中）开始计时，直到找到大厅为止，仅在程序看到匹配过程时有效。自定义对局没有等待时间。',
    'Map-Namen oben einfügen (wie bei den mitgelieferten Karten)':
        '在顶部写上地图名称（与自带地图一样）',
    'Das Bild hat oben schon einen Namen – es wird keiner hinzugefügt.':
        '图片顶部已有名称，不再添加。',
    'Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.':
        '按照自带地图的样式，在地图上方用带阴影的白字写上地图名称。如果图片顶部已有名称，则不做任何操作。旋转地图时名称保持正向。',
    'Drehen':
        '旋转',
    'Karte drehen':
        '旋转地图',
    'Etage wechseln':
        '切换楼层',
    'Beide Etagen':
        '两层',
    'Etage {n} von {total}':
        '楼层 {n}/{total}',
    'Diese Map hat nur eine Etage.':
        '此地图只有一层。',
    'Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → unten → oben → beide. Gilt bis zur nächsten Map.':
        '切换多层地图（Midwich）的显示方式：两层上下排列 → 底层 → 顶层 → 两层。持续到下一张地图。',
    'Etagen untereinander zeigen':
        '多层地图上下排列显示',
    'An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ oder der Hotkey schaltet jederzeit um.':
        '开启：多层地图（Midwich）将所有楼层上下排列显示，顶层在上、底层在下，在空间允许的情况下每层与普通地图一样大。关闭：从底层开始显示。“楼层”按钮或快捷键随时可以切换。',
    '{map} um {deg}° gedreht.':
        '{map} 已旋转 {deg}°。',
    'Drehung für {map} entfernt.':
        '已移除 {map} 的旋转。',
    'Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name darüber bleibt aufrecht, die Zahlen in der Karte drehen sich mit.':
        '将当前显示的地图顺时针旋转 90°（每张地图分别记住）。上方的地图名称保持正向，地图内的数字随之旋转。',
    'Eigene Grösse für {map} entfernt – es gilt wieder der Schieberegler.':
        '已移除 {map} 的自定义大小，重新使用滑块设置。',
    'Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder der Schieberegler für alle Maps.':
        '移除当前显示地图的自定义大小和旋转，重新使用适用于所有地图的滑块。',
    'Deckkraft':
        '不透明度',
    'Nur zeigen, wenn DBD das aktive Fenster ist':
        '仅在 DBD 为活动窗口时显示',
    'Map-Namen über der Karte anzeigen':
        '在地图上方显示地图名称',
    'Rundentimer unter der Karte anzeigen':
        '在地图下方显示对局计时器',
    'Transparenter Rand um die Karte':
        '地图周围的透明边缘',
    'Map beim Match-Start automatisch erkennen':
        '对局开始时自动识别地图',
    'Overlay ausblenden, sobald ich nicht mehr in der Runde bin':
        '离开对局后立即隐藏悬浮窗',
    'erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD':
        '检测结算界面、大厅/菜单、加载界面以及 DBD 关闭',
    'Overlay pausieren, solange ein DBD-Menü offen ist':
        '打开 DBD 菜单时暂停悬浮窗',
    'erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)':
        '通过可见的鼠标指针检测（ESC 菜单、结算界面、大厅）',
    'Spielsprache (Map-Namen)':
        '游戏语言（地图名称）',
    'Erweitert':
        '高级',
    'Erweitert (Fehlersuche)':
        '高级（故障排除）',
    'Technik':
        '技术',
    'Punkte der Score Events oben rechts zählen': '统计右上角得分事件的分数',
    'im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde': '比赛中每秒最多查看该角落 4 次；各类别的分数随对局保存',
    'Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.': '比赛中读取右上角的得分事件（名称、分数、按图标判断的类别、圆环的填充程度），每个只计一次 – 各类别的分数随后随对局保存。',
    'Punkte dieser Runde (gezählt, oben rechts): {points}': '本局分数（右上角统计）：{points}',
    'Auch erkennen, wenn andere Fenster über DBD liegen':
        '其他窗口遮挡 DBD 时也进行识别',
    'Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist':
        '像 OBS 一样进行窗口捕获，仅在 DBD 处于后台时',
    'Scans/Sek.':
        '扫描/秒',
    'Rundenende-Erkennung: {state}':
        '对局结束检测：{state}',
    'Debug-Bilder speichern':
        '保存调试图片',
    'Banner jeder Erkennung für „Erkennung prüfen“ sammeln':
        '为“检查识别”保留每次识别的横幅',
    '{n} Banner gesammelt':
        '已保留 {n} 个横幅',
    '1 Banner gesammelt':
        '已保留 1 个横幅',
    'letzte Prüfung: {hits} von {total} erkannt':
        '上次检查：{total} 个中识别出 {hits} 个',
    'Erkennung prüfen':
        '检查识别',
    'Korpus exportieren …':
        '导出语料库…',
    'Korpus exportieren':
        '导出语料库',
    'Korpus-Ordner öffnen':
        '打开语料库文件夹',
    'Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map.':
        '尚未保留横幅，每识别一张地图就会保留一个。',
    'Erkennung prüfen: {n} Banner werden neu gelesen …':
        '检查识别：正在重新读取 {n} 个横幅…',
    'Erkennung prüfen fehlgeschlagen: {error}':
        '检查识别失败：{error}',
    '{hits} von {total} Bannern wieder erkannt ({seconds} s).':
        '{total} 个横幅中重新识别出 {hits} 个（{seconds} 秒）。',
    '{n} nicht lesbar.':
        '{n} 个无法读取。',
    'Erkennung prüfen: {text}':
        '检查识别：{text}',
    'Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}':
        '检查识别 – {stamp}：应为 {want}，读取到“{read}” → {got}',
    'Die Treffer, die fehlen, stehen im Log.':
        '未识别出的横幅已写入日志。',
    'Korpus exportiert: {n} Dateien nach {path}':
        '语料库已导出：{n} 个文件到 {path}',
    'Korpus exportieren fehlgeschlagen: {error}':
        '导出语料库失败：{error}',
    'Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen zeigen; er bleibt auf diesem PC.':
        '每识别一张地图，就在数据文件夹的 corpus/ 下保留横幅线周围的部分（名称和领域），最多 300 个，作为“检查识别”的基础。该部分可能包含带玩家名称的 HUD 左边缘；它只保存在这台电脑上。',
    'Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.':
        '用识别功能重新读取所有保留的横幅，统计有多少能再次得出已保存的地图，适用于更新后或更改游戏语言后。在后台运行，结果写入日志。',
    'Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.':
        '将所有保留的横幅及其详细信息打包成 ZIP 文件，例如提供给本项目的测试使用。请先查看图片：它们可能包含玩家名称。',
    'Öffnet den Ordner corpus/ im Datenordner.':
        '打开数据文件夹中的 corpus/ 文件夹。',
    'Bildschirm jetzt scannen':
        '立即扫描屏幕',
    'Diagnose kopieren':
        '复制诊断信息',
    'Serverregionen':
        '服务器区域',
    'Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie anwendest und DBD neu startest.':
        '对勾：DBD 当前在此匹配。锁：已屏蔽。带边框：你的选择。应用并重启 DBD 后生效。',
    'Region':
        '区域',
    'Ping messen':
        '测量延迟',
    'Auswahl anwenden':
        '应用选择',
    'Alles freigeben':
        '全部允许',
    'Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder erlaubt noch verboten – du entscheidest selbst.':
        '使用 VPN 时仍可能连到其他地方。BHVR 既未允许也未禁止此类程序，由你自行决定。',
    'Warte auf Windows (Administratorrechte) …':
        '正在等待 Windows（管理员权限）…',
    'Aus':
        '关',
    'DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.':
        'DBD 以 {w}×{h} 运行，小于 1920×1080：大厅按钮和杀手名称的识别不太可靠，地图几乎不受影响。如有可能，请把窗口调大。',
    'DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.':
        'DBD 窗口比 16:9 更窄（{w}×{h}）：此形状未经测试，地图和对局结束识别可能出错。最稳妥：16:9 或更宽。',
    'hosts-Datei nicht lesbar: {error}':
        '无法读取 hosts 文件：{error}',
    'DBD sucht zurzeit nur hier: {regions}.':
        'DBD 目前只在此匹配：{regions}。',
    'DBD sucht zurzeit überall ausser hier: {regions}.':
        'DBD 目前在以下区域之外的所有区域匹配：{regions}。',
    '(keine)':
        '（无）',
    'Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.':
        '没有生效的自定义选择，但其他条目屏蔽了一些区域。',
    'Keine Region gesperrt – DBD wählt selbst.':
        '未屏蔽任何区域，由 DBD 自行选择。',
    'anderen Programmen':
        '其他程序',
    ' Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).':
        ' 有 {n} 个来自 {who} 的 DBD 服务器条目（应用时会被替换）。',
    'Serverregionen: {text}':
        '服务器区域：{text}',
    'Messe Ping zu den Serverregionen …':
        '正在测量到各服务器区域的延迟…',
    'Ping fehlgeschlagen: {error}':
        '测量延迟失败：{error}',
    'Keine Region hat geantwortet (Internet/Firewall/VPN?).':
        '没有区域响应（网络/防火墙/VPN？）。',
    'Bitte mindestens eine Region auswählen.':
        '请至少选择一个区域。',
    '{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server werden dabei entfernt.':
        '将移除其他程序（例如 Make Your Choice）为 DBD 服务器添加的 {n} 个现有条目。',
    'Danach DBD neu starten, damit es wirkt.':
        '之后请重新启动 DBD 使其生效。',
    'Serverregionen anwenden':
        '应用服务器区域',
    'Nur noch {names} erlaubt':
        '仅允许 {names}',
    'Es ist nichts gesperrt.':
        '未屏蔽任何内容。',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?':
        '要从 hosts 文件中移除所有对 DBD 服务器区域的屏蔽（包括 Make Your Choice 的）吗？',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?':
        '要从 hosts 文件中移除所有对 DBD 服务器区域的屏蔽吗？',
    'Serverregionen freigeben':
        '允许服务器区域',
    'Alle Regionen freigegeben':
        '已允许所有区域',
    'Serverregionen: {text}. DBD neu starten, damit es wirkt.':
        '服务器区域：{text}。请重新启动 DBD 使其生效。',
    'Übernommen. DBD jetzt neu starten.':
        '已应用。请立即重新启动 DBD。',
    'Keine Änderung nötig.':
        '无需更改。',
    'unbekannter Fehler':
        '未知错误',
    'Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren Regionen unabhängig von der hosts-Datei. In Make Your Choice „Revert to Default“ drücken.':
        '发现 Make Your Choice 的防火墙规则（“Enforced”），它们会无视 hosts 文件屏蔽区域。请在 Make Your Choice 中点击“Revert to Default”。',
    'Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).':
        '注意：Make Your Choice 的防火墙规则处于生效状态（见日志）。',
    'Europa':
        '欧洲',
    'Amerika':
        '美洲',
    'Asien':
        '亚洲',
    'Ozeanien':
        '大洋洲',
    'frei':
        '已允许',
    'gesperrt':
        '已屏蔽',
    'gesperrt (fremd)':
        '已屏蔽（其他程序）',
    'umgeleitet (fremd)':
        '已重定向（其他程序）',
    'Frankfurt':
        '法兰克福',
    'Irland':
        '爱尔兰',
    'London':
        '伦敦',
    'USA Ost (N. Virginia)':
        '美国东部（弗吉尼亚北部）',
    'USA Ost (Ohio)':
        '美国东部（俄亥俄）',
    'USA West (N. Kalifornien)':
        '美国西部（加利福尼亚北部）',
    'USA West (Oregon)':
        '美国西部（俄勒冈）',
    'Kanada (Zentral)':
        '加拿大（中部）',
    'Südamerika (São Paulo)':
        '南美洲（圣保罗）',
    'Tokio':
        '东京',
    'Seoul':
        '首尔',
    'Mumbai':
        '孟买',
    'Singapur':
        '新加坡',
    'Hongkong':
        '香港',
    'Sydney':
        '悉尼',
    'Name nicht auflösbar':
        '无法解析名称',
    'Start mit Administratorrechten fehlgeschlagen (Fehler {code}).':
        '以管理员权限启动失败（错误 {code}）。',
    'Abgebrochen (keine Administratorrechte erteilt).':
        '已取消（未授予管理员权限）。',
    'Fehler: {error}':
        '错误：{error}',
    'Statistik':
        '统计',
    'Log':
        '日志',
    'Maps':
        '地图',
    'Map':
        '地图',
    'Runden':
        '对局',
    'Ø Dauer':
        '平均时长',
    'Letzte Runden':
        '最近对局',
    'Gesamter Zeitraum':
        '全部时间',
    'Heute':
        '今天',
    'Diese Woche':
        '本周',
    'Dieser Monat':
        '本月',
    'Dieses Jahr':
        '今年',
    'Alle Regionen':
        '所有区域',
    'Alle Killer':
        '所有杀手',
    'Häufigste Map':
        '最常见地图',
    'Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen bisherigen Runden.':
        '所选名称（皮肤或新杀手）从现在起计为所选杀手，过去的所有对局也一样。',
    'Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen wurden.':
        '移除所有自己的杀手分配；名称将恢复为读取时的样子。',
    'Zuordnen':
        '分配',
    'Warte auf Map':
        '正在等待地图',
    'Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf Map“, darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, wenn du die Karte selbst ausgeblendet hast.':
        'DBD 运行且未显示地图时，悬浮窗会显示一张小卡片：“正在等待地图”，下方是匹配/大厅状态（例如“匹配中：02:13 · Nurse”）或上一局。如果是你自己隐藏了地图，则不显示。',
    'Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen':
        '没有地图时：显示“正在等待地图”和大厅状态',
    'Killer der Runde:':
        '本局杀手：',
    'Killer setzen':
        '设置杀手',
    'Notiz zum Killer:':
        '关于杀手的备注：',
    'Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden':
        '此时段（{span} 时）最快：{region}，等待 {wait}（中位数），{n} 局',
    'Ø {ping} ms':
        '平均 {ping} 毫秒',
    'danach {region} ({wait})':
        '其次 {region}（{wait}）',
    'Notiz speichern':
        '保存备注',
    'Notiz zu {killer} gespeichert.':
        '已保存关于 {killer} 的备注。',
    'Notiz zu {killer} gelöscht.':
        '已移除关于 {killer} 的备注。',
    'Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der Map-Notiz, sobald dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der Lobby). Leer speichern löscht sie.':
        '你对标记杀手的备注，例如“灵活，别翻窗”。只要该杀手出现在对局中（你自己使用的杀手，或作为幸存者时大厅中的杀手），就会在游戏中显示在地图备注下方。保存为空即可移除。',
    'Killer konnte nicht gespeichert werden: {error}':
        '无法保存杀手：{error}',
    'Killer für {map} ({when}) auf {killer} gesetzt.':
        '{map}（{when}）的杀手已设为 {killer}。',
    'Map der Runde:':
        '本局地图：',
    'Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, eigener Rekord und die Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.':
        '仅为标记的对局设置地图，用于横幅读取错误的情况。统计、个人战绩和与比赛数据的关联会随之更新；录像保留原名称。',
    'Map setzen':
        '设置地图',
    'Map konnte nicht gespeichert werden: {error}':
        '无法保存地图：{error}',
    'Map der Runde vom {when} auf {map} gesetzt.':
        '{when} 的对局地图已设为 {map}。',
    'Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie fälschlich als Survivor gezählt wurde oder der Name falsch gelesen wurde.':
        '仅为所选对局设置杀手并将其计为杀手对局，例如被错误计为幸存者或名称读取错误时。',
    'Zuordnungen löschen':
        '删除分配',
    '„{name}“ zählt jetzt als {killer}.':
        '“{name}”现在计为 {killer}。',
    'Alle eigenen Killer-Zuordnungen löschen?':
        '删除所有自己的杀手分配吗？',
    'Killer-Zuordnungen gelöscht.':
        '杀手分配已删除。',
    'ohne Region':
        '无区域',
    'Anteil':
        '占比',
    'Wann':
        '时间',
    'Dauer':
        '时长',
    'Alle Runden löschen …':
        '删除所有对局…',
    'Runde löschen':
        '删除对局',
    'Ø {kills} Kills · {n} Runden':
        '平均 {kills} 击杀 · {n} 局',
    'Killer: Ø {kills} Kills, {four}× 4K ({n})':
        '杀手：平均 {kills} 击杀，{four} 次 4 杀（{n}）',
    'Survivor: {share} entkommen ({n})':
        '幸存者：{share} 逃脱（{n}）',
    '{share} entkommen · {n} Runden':
        '{share} 逃脱 · {n} 局',
    'Eigene Bilanz unter dem Timer':
        '在计时器下方显示个人战绩',
    'Eigene Notiz unter dem Timer':
        '在计时器下方显示自己的备注',
    'Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.':
        '在对局计时器下方显示你对该地图的备注，在“地图”页面中编写（点击地图或右键 → “编辑备注…”），最多四行。',
    'Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer gezeigt (höchstens vier Zeilen). Leer = keine Notiz.':
        '你对这张地图的备注，输入时自动保存，并在游戏中显示在计时器下方（最多四行）。留空 = 无备注。',
    'Eigene Notiz (im Spiel unter dem Timer)':
        '自己的备注（游戏中显示在计时器下方）',
    'z. B. Shack links vom Main, Gen im Keller …':
        '例如：主建筑左边是小屋，地下室有发电机…',
    'Notiz bearbeiten …':
        '编辑备注…',
    'Map-Stile':
        '地图样式',
    'Alle auf einmal':
        '全部一起',
    'Kartenstile für {map} werden im Hintergrund erstellt.':
        '正在后台生成 {map} 的地图样式。',
    'Kartenstil {style} für {map} wird im Hintergrund erstellt.':
        '正在后台生成 {map} 的地图样式 {style}。',
    'Eigene Notiz':
        '自己的备注',
    'Eigene Notiz: {note}':
        '自己的备注：{note}',
    'Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.':
        '在对局计时器下方显示你在这张地图上的表现：作为杀手的平均击杀数，作为幸存者的逃脱占比，基于有统计页面数据的对局，满 3 局后显示。',
    'Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch erkannt wurde. Fragt vorher nach.':
        '从统计中移除标记的对局，例如对局中途读错的地图。会先询问。',
    'Runde {what} aus der Statistik löschen?':
        '要从统计中删除对局 {what} 吗？',
    'Runde konnte nicht gelöscht werden: {error}':
        '无法删除对局：{error}',
    'Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte noch einmal auswählen.':
        '未删除任何内容：这些对局在此期间已更改。请重新选择。',
    'Runde gelöscht: {map} ({when}).':
        '对局已删除：{map}（{when}）。',
    'Noch keine Runden gespeichert.':
        '尚未保存任何对局。',
    'Alle Runden löschen':
        '删除所有对局',
    'Alle gespeicherten Runden löschen? Vorher wird eine Kopie in {folder}/ angelegt.':
        '删除所有已保存的对局吗？会先复制一份到 {folder}/。',
    'Es sind keine Runden gespeichert.':
        '没有已保存的对局。',
    'Die Kopie in {folder}/ konnte nicht angelegt werden – die Runden bleiben gespeichert.':
        '无法在 {folder}/ 中创建副本，对局仍保留。',
    '1 Änderung wartet noch: anwenden und DBD neu starten.':
        '有 1 项更改待应用：请应用并重启 DBD。',
    '{n} Änderungen warten noch: anwenden und DBD neu starten.':
        '有 {n} 项更改待应用：请应用并重启 DBD。',
    'Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine Montage (mehrere markieren: Strg- oder Umschalt-Klick).':
        '在大编辑器中依次打开标记的对局或片段，合成一个合集（标记多个：Ctrl 或 Shift 点击）。',
    'Ursache: {cause}':
        '原因：{cause}',
    'Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.':
        '未选择任何区域，“应用选择”至少需要选择一个。',
    'Anwenden':
        '应用',
    'Freigeben':
        '解除屏蔽',
    'Importieren':
        '导入',
    'Markieren':
        '标记',
    "Runde läuft noch":
        "对局仍在进行",
    "Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und bleibt erhalten.":
        "如果现在退出 Fog Scout，这场对局将不会完整记录。正在进行的录制会在此处结束并保留。",
    "Weiterlaufen lassen":
        "继续运行",
    'Trotzdem beenden':
        '仍然退出',
    'Rundenverlauf gelöscht.':
        '对局记录已删除。',
    'Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, vorher kommt eine Kopie in den Ordner backup.':
        '删除所有已保存的对局（文件 rounds.jsonl），会先询问；之前会先复制一份到备份文件夹。',
    'Leeren':
        '清空',
    'Log-Datei öffnen':
        '打开日志文件',
    'Sprache und Darstellung':
        '语言和外观',
    'Wirkt nach dem nächsten Start des Programms.':
        '下次启动程序时生效。',
    'Sprache geändert – wirkt nach dem nächsten Start des Programms.':
        '语言已更改，下次启动程序时生效。',
    'Dark Mode':
        '深色模式',
    'Hotkeys':
        '快捷键',
    'Standard':
        '默认值',
    'Zum Ändern anklicken und die neue Tastenkombination drücken.':
        '点击以更改，然后按下新的组合键。',
    'Start und Infobereich':
        '启动和通知区域',
    'Beim Minimieren in den Infobereich':
        '最小化到通知区域',
    'Mit Windows starten':
        '随 Windows 启动',
    'Updates':
        '更新',
    'Beim Start Updates installieren':
        '启动时安装更新',
    'nur über start.bat bzw. die Desktop-Verknüpfung; eigene Änderungen werden nie überschrieben':
        '仅通过 start.bat 或桌面快捷方式；你自己的修改永远不会被覆盖',
    'Eigene Map-Zuordnungen':
        '自己的地图分配',
    'Jetzt nach Updates suchen':
        '立即检查更新',
    'Aktualisieren und neu starten':
        '更新并重启',
    'Suche nach Updates …':
        '正在检查更新…',
    "Bei neuem Update":
        "有新版本时",
    "Pop-up zeigen":
        "显示弹窗",
    "Automatisch installieren":
        "自动安装",
    "Nicht suchen":
        "不检查",
    "Update verfügbar":
        "有可用更新",
    "Fog Scout {version} ist da – zum Installieren das Fenster öffnen.":
        "Fog Scout {version} 已发布 – 打开窗口即可安装。",
    "Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst sich danach und startet neu.":
        "Fog Scout {version}（构建 {build}）已发布。现在下载并安装吗？之后程序会关闭并重新启动。",
    "Die automatische Installation dieses Updates ist nicht durchgelaufen.":
        "此更新的自动安装未完成。",
    "Update auf Fog Scout {version}":
        "更新到 Fog Scout {version}",
    "Download":
        "下载",
    "Prüfung":
        "检查",
    "Installation":
        "安装",
    "Wird heruntergeladen":
        "正在下载",
    "Bereit zum Installieren":
        "可以安装",
    "Wird installiert":
        "正在安装",
    "Warten auf deine Zustimmung":
        "等待你的许可",
    "Update unterbrochen":
        "更新已中断",
    "Erneut versuchen":
        "重试",
    "Minimieren":
        "最小化",
    "{got} von {total} MB":
        "{got} / {total} MB",
    "noch etwa {n} s":
        "大约还需 {n} 秒",
    "noch etwa {n} min":
        "大约还需 {n} 分钟",
    "Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter.":
        "Windows 会询问是否允许安装程序进行更改。选择“是”即可继续。",
    "Windows fragt nach Administratorrechten …": "Windows 正在请求管理员权限……",
    "Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet Fog Scout neu.":
        "Fog Scout 即将关闭。随后安装程序会显示进度并重新启动 Fog Scout。",
    "Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind.":
        "DBD、录制和编辑器全部关闭后即会安装。",
    "Später":
        "稍后",
    'Update-Prüfung fehlgeschlagen: {error}':
        '检查更新失败：{error}',
    'Kein Update – Version {version} (Build {build}) ist aktuell.':
        '没有更新，版本 {version}（构建 {build}）已是最新。',
    'Update verfügbar: {old} → {new} (Build {build}).':
        '有可用更新：{old} → {new}（构建 {build}）。',
    'Lade Update …':
        '正在下载更新…',
    'GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.':
        'GitHub 暂时没有响应（HTTP {code}），请几分钟后重试。',
    'Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.':
        'GitHub 没有响应（超时/连接问题），请稍后重试。',
    'GitHub antwortet nicht – neuer Versuch {n} von {total} …':
        'GitHub 没有响应，第 {n}/{total} 次尝试…',
    'Lade Update … {pct} %':
        '正在下载更新… {pct} %',
    'Update nicht geladen: {error}':
        '更新未下载：{error}',
    'Update {version} (Build {build}) geladen und geprüft.':
        '更新 {version}（构建 {build}）已下载并通过校验。',
    'Update installieren':
        '安装更新',
    'Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt installieren? Das Programm schliesst sich und startet danach neu.':
        'Fog Scout {version}（构建 {build}）已下载并通过 SHA-256 校验。现在安装吗？程序将关闭，之后重新启动。',
    'Installieren':
        '安装',
    'Programm schliesst sich und installiert das Update …':
        '程序正在关闭并安装更新…',
    'Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder fehlt. Bitte das Update noch einmal laden.':
        '更新未启动：安装文件在下载后已被更改或丢失。请重新下载更新。',
    'Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen ({error}). Bitte das Update noch einmal laden.':
        '更新未启动：无法安全地放置安装文件（{error}）。请重新下载更新。',
    'Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). Erneut versuchen oder das Setup selbst starten:\n{path}':
        '无法启动安装程序（取消了管理员提示？）。请重试或自行启动安装程序：\n{path}',
    'Neustart nicht möglich: {error}':
        '无法重新启动：{error}',
    'Nur unter Windows: bitte das Programm über start.bat neu starten.':
        '仅限 Windows：请通过 start.bat 重新启动程序。',
    'Programm startet neu und installiert das Update …':
        '程序正在重新启动并安装更新…',
    'Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert wird erst mit „Aktualisieren und neu starten“.':
        '向 GitHub 查询是否有新版本（仅在此次点击时）。只有点击“更新并重启”才会安装。',
    'Beendet das Programm und startet es über start.bat neu – dabei wird das Update installiert. Die installierte Version lädt das Setup, prüft es per SHA-256 und fragt vor dem Installieren.':
        '关闭程序并通过 start.bat 重新启动，由它安装更新。已安装的版本会下载安装程序，用 SHA-256 校验，并在安装前询问。',
    'Alle löschen':
        '全部删除',
    'Datenordner öffnen':
        '打开数据文件夹',
    'Karten-Ordner öffnen':
        '打开地图文件夹',
    'liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.':
        '对于游戏只读取屏幕像素和窗口信息，不向游戏发送任何输入。',
    'Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene Gefahr (siehe LICENSE).':
        '非官方粉丝工具，未经 Behaviour Interactive 认可，使用风险自负（见 LICENSE）。',
    'Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca Fontanot (DBD Map Overlay).':
        '地图图片：Lethia 和 diesermerlin（hens333.com/callouts，经 Hens 许可）· 地图名称：Luca Fontanot（DBD Map Overlay）。',
    'Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen.':
        '无。未知的地图名称可在对局结束后在主窗口中分配。',
    'Eigene Zuordnungen':
        '自己的分配',
    'Alle eigenen Map-Zuordnungen löschen?':
        '删除所有自己的地图分配吗？',
    'Eigene Map-Zuordnungen gelöscht.':
        '自己的地图分配已删除。',
    'Spielsprachen: {langs}':
        '游戏语言：{langs}',
    'Wird eingerichtet …':
        '正在设置…',
    'Startet ab jetzt mit Windows im Infobereich.':
        '从现在起随 Windows 启动到通知区域。',
    'Startet nicht mehr mit Windows.':
        '不再随 Windows 启动。',
    'Startet ab jetzt mit Windows im Infobereich (abschaltbar unter Einstellungen → Allgemein).':
        '从现在起随 Windows 启动到通知区域（可在“设置 → 常规”中关闭）。',
    'Autostart mit Windows fehlgeschlagen: {error}':
        '无法设置随 Windows 启动：{error}',
    'Fehlgeschlagen: {error}':
        '失败：{error}',
    'Nur unter Windows.':
        '仅限 Windows。',
    'Einrichtung der Verknüpfung fehlgeschlagen: {error}':
        '设置快捷方式失败：{error}',
    'Verknüpfung erstellt: {path}':
        '快捷方式已创建：{path}',
    'Aufgabe konnte nicht angelegt werden: {error}':
        '无法创建计划任务：{error}',
    'Verknüpfung konnte nicht angelegt werden: {error}':
        '无法创建快捷方式：{error}',
    'Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.':
        '通知区域图标不可用（{error}），最小化照常工作。',
    'Öffnen nur unter Windows: {path}':
        '打开功能仅在 Windows 上可用：{path}',
    'Kann {path} nicht öffnen: {error}':
        '无法打开 {path}：{error}',
    'Fenster öffnen':
        '打开窗口',
    'Beenden':
        '退出',
    'Hotkey: {keys}':
        '快捷键：{keys}',
    'Hotkey {keys} ({action}) nicht verfügbar: {why}.':
        '快捷键 {keys}（{action}）不可用：{why}。',
    '{n} Hotkey(s) nicht verfügbar – siehe Log.':
        '{n} 个快捷键不可用，详见日志。',
    '– aus –':
        '– 关 –',
    'Tasten drücken …':
        '请按键…',
    'Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus.':
        '请按下新的组合键：Esc 取消，Delete 关闭此快捷键。',
    '{keys} ist schon „{action}“ – andere wählen.':
        '{keys} 已用于“{action}”，请选择其他组合。',
    'aus':
        '关',
    'an':
        '开',
    'Hotkey {action}: {keys}.':
        '快捷键 {action}：{keys}。',
    'Standard-Hotkeys wiederhergestellt.':
        '已恢复默认快捷键。',
    'Strg':
        'Ctrl',
    'Taste „{key}“ geht nicht als Hotkey':
        '按键“{key}”不能用作快捷键',
    'Bitte mit Strg und/oder Alt kombinieren':
        '请与 Ctrl 和/或 Alt 组合使用',
    'schon von einem anderen Programm belegt':
        '已被其他程序占用',
    'keine gültige Tastenkombination':
        '不是有效的按键组合',
    'Für „{map}“ gibt es kein Bild.':
        '没有“{map}”的图片。',
    'Bild konnte nicht geladen werden: {path} ({error})':
        '无法加载图片：{path}（{error}）',
    'Map gewählt: {map}':
        '已选择地图：{map}',
    'Noch keine Map gewählt.':
        '尚未选择地图。',
    'Overlay eingeblendet.':
        '悬浮窗已显示。',
    'Overlay ausgeblendet.':
        '悬浮窗已隐藏。',
    '„{map}“ hat nur ein Layout.':
        '“{map}”只有一种布局。',
    'Layout manuell gewechselt':
        '已手动更改布局',
    'Scanne den Bildschirm nach Map- oder Realm-Namen …':
        '正在屏幕上搜索地图或领域名称…',
    'Testanzeige':
        '测试显示',
    'Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – nochmal drücken beendet den Test.':
        '测试：悬浮窗在正常位置显示 10 秒，包含系统数值、“今日”和音乐（没有数据时使用示例值）。再按一次结束测试。',
    'Links':
        '左',
    'Mittig':
        '居中',
    'Rechts':
        '右',
    'Im Balken':
        '在黑边内',
    'Abstand':
        '间距',
    'Zeile CPU (Temperatur, Last)':
        'CPU 行（温度、负载）',
    'Zeile GPU (Temperatur, Last)':
        'GPU 行（温度、负载）',
    'Zeile Hotspot / GPU-Speicher (HWiNFO)':
        '热点/显存温度行（HWiNFO）',
    'Zeile VRAM':
        'VRAM 行',
    'Zeile RAM':
        'RAM 行',
    'Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.':
        '开启/关闭系统数值的该行。“CPU/GPU 降频”警告始终显示。',
    'Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.':
        '开启/关闭系统数值的该行。热点和显存结温仅在使用 HWiNFO 时提供。',
    'Zeile in den Systemwerten an/aus.':
        '开启/关闭系统数值的该行。',
    'Test beendet.':
        '测试已结束。',
    'Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert).':
        '诊断信息已复制到剪贴板（同时保存为 diagnose.txt）。',
    'Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü (Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey.':
        '用鼠标拖动每个元素（在游戏中或预览中）：地图、信息、系统数值、今日、输入、音乐。右键单击元素 = 菜单（隐藏、重置位置、锁定），Ctrl+鼠标滚轮 = 大小。然后点击“完成”或按快捷键。',
    '{name} wieder an seinem üblichen Platz.':
        '{name} 已回到原位。',
    'Karte':
        '地图',
    'Systemwerte':
        '系统数值',
    'Musik':
        '音乐',
    'Eingaben':
        '输入',
    'Verschieben aktiv – ziehen (rastet ein, Alt = frei), Pfeiltasten = fein, Ecke/Strg+Mausrad = Grösse, Rechtsklick = Menü':
        '移动已开启：拖动（自动吸附，Alt = 自由移动），方向键 = 微调，角落/Ctrl+滚轮 = 大小，右键单击 = 菜单',
    'Position zurücksetzen':
        '重置位置',
    'Rückgängig':
        '撤销',
    'Karte darf grösser als der Balken werden':
        '地图可以比黑边更大',
    'Alle Maps gleich gross':
        '所有地图大小相同',
    'Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.':
        '每张地图都放进同一个正方形：较长的一边与大小滑块一致，宽地图也一样。大小的更改（滑块、热键、Ctrl+滚轮）将作用于所有地图，而不只是当前显示的地图；单张地图自己的大小暂不生效。按窗口大小分别记住。',
    'Realm und Map-Name im Kopf der Karte':
        '卡片标题中显示领域和地图名称',
    'Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.':
        '关闭：卡片不显示领域和地图名称，只显示地图图片和各行信息。在经典样式中，画在地图图片里的名称会被裁掉。',
    'alle Maps':
        '所有地图',
    'Karte füllt den Balken aus':
        '地图填满黑边',
    'Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der Bildhöhe).':
        '允许任意地图大小：地图比黑边宽时，它停在黑边的外缘并延伸到游戏画面中。关闭：地图永远不会比黑边宽（在 3440×1440 上约为高度的 31 %）。',
    'Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.':
        '地图放大到从左到右填满黑边（边距除外）；此时大小滑块不再生效。较高的地图在达到画面高度时停止。',
    'Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.':
        '撤销上一次位置或大小的更改（地图、系统数值、音乐），在此页面也可按 Ctrl+Z。一次完整的拖动算作一步。',
    'Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild 3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.':
        '为每种 DBD 窗口大小分别记住每个元素的位置和大小（例如全屏 3440×1440 和较小的窗口），DBD 以该大小运行时会自动加载。',
    'Nichts rückgängig zu machen.':
        '没有可撤销的操作。',
    'Position/Grösse rückgängig gemacht.':
        '位置/大小已撤销。',
    'Position und Grösse je DBD-Fenstergrösse merken':
        '按 DBD 窗口大小记住位置和大小',
    'DBD-Fenster {size}: Layout für diese Grösse geladen.':
        'DBD 窗口 {size}：已加载此大小的布局。',
    'DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.':
        'DBD 窗口 {size}：新的大小，从现在起会为它记住布局。',
    'Position zurückgesetzt (automatisch).':
        '位置已重置（自动）。',
    'keine Map':
        '无地图',
    'ausgeblendet':
        '已隐藏',
    'Menü offen':
        '菜单已打开',
    'aktives Fenster ist {window}':
        '活动窗口是 {window}',
    'DBD-Fenster {w}×{h}':
        'DBD 窗口 {w}×{h}',
    'Bildschirm':
        '屏幕',
    'Overlay sichtbar bei {pos} über {src}.':
        '悬浮窗显示在 {src} 上的 {pos}。',
    'Overlay pausiert: {reason}.':
        '悬浮窗已暂停：{reason}。',
    '{text} – Details in fogscout.log':
        '{text}，详见 fogscout.log',
    '{text} ({n}× seit {since}) – Details in fogscout.log':
        '{text}（自 {since} 起 {n} 次），详见 fogscout.log',
    'Erkennung neu gestartet ({n}/{total})':
        '识别已重新启动（{n}/{total}）',
    'Map-Banner gefunden, lese …':
        '已找到地图横幅，正在读取…',
    'automatisch erkannt ({p})':
        '自动识别（{p}）',
    'Layout {n} ({p})':
        '布局 {n}（{p}）',
    'Rundentimer gestartet.':
        '对局计时器已启动。',
    'Rundentimer gestoppt: {time}.':
        '对局计时器已停止：{time}。',
    'Erkannt: {map} – gelesen „{name}“ / „{realm}“':
        '已识别：{map}，读取到“{name}”/“{realm}”',
    'Layout unsicher – falls falsch: Layout-Knopf oder {keys}.':
        '布局不确定，如有错误：使用布局按钮或 {keys}。',
    'Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner gibt es nur am Rundenstart, und die Lesung war nicht eindeutig.':
        '在对局中途读取到“{name}”/“{realm}”（最接近：{map}），已忽略：地图横幅只在对局开始时出现，且读取结果不明确。',
    'Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen oder mit „Zuordnen …“ dauerhaft zuordnen.':
        '看到了横幅，但不是已知地图：“{text}”。请手动选择地图，或用“分配…”永久分配。',
    'Runde vorbei ({reason}) – Overlay ausgeblendet.':
        '对局结束（{reason}），悬浮窗已隐藏。',
    'Runde vorbei ({reason}).':
        '对局结束（{reason}）。',
    'Menü offen – Overlay pausiert.':
        '菜单已打开，悬浮窗已暂停。',
    'Zurück im Spiel – Overlay wieder sichtbar.':
        '回到游戏中，悬浮窗重新显示。',
    'Die Erkennung ist abgestürzt – Details in fogscout.log':
        '识别功能崩溃，详见 fogscout.log',
    'Die Erkennung ist abgestürzt:':
        '识别功能崩溃：',
    'Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.':
        '识别功能崩溃，请重新启动 Fog Scout。',
    'Nichts gefunden':
        '未找到',
    'Runde gilt jetzt für {map} (vorher {old}).':
        '该对局现在计为 {map}（之前：{old}）。',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird nichts gespeichert.':
        '无法读取 settings.json（{error}），已加载默认值。重新启动前不会保存任何内容。',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als settings.json.broken daneben.':
        '无法读取 settings.json（{error}），已加载默认值，旧文件保留为 settings.json.broken。',
    'Scan fehlgeschlagen: {error}':
        '扫描失败：{error}',
    'per Scan gefunden: „{text}“':
        '通过扫描找到：“{text}”',
    'Scan ({s} s): {map}':
        '扫描（{s} 秒）：{map}',
    'Realm „{realm}“ hat nur diese Map':
        '领域“{realm}”只有这一张地图',
    'Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.':
        '扫描：找到领域“{realm}”，请在列表中选择地图。',
    'Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.':
        '扫描（{s} 秒）：屏幕上没有地图或领域名称。',
    'Ergebnisbildschirm':
        '结算界面',
    'Lobby/Menü':
        '大厅/菜单',
    'Ladebildschirm':
        '加载界面',
    'Clip wird geladen …':
        '正在加载片段…',
    'Vorschaubild und Zeitleiste kommen aus der Aufnahme.':
        '预览图和时间轴从录像中读取。',
    '{n} von {total} Bildern':
        '{n}/{total} 张图片',
    'Lädt länger als erwartet – das Fenster ist trotzdem bedienbar.':
        '比预期耗时更长，但窗口仍可使用。',
    'DBD wurde geschlossen':
        'DBD 已关闭',
    'Menü/Lobby (Mauszeiger lange sichtbar)':
        '菜单/大厅（鼠标指针长时间可见）',
    'keine Map angezeigt':
        '未显示地图',
    'Runde vorbei ({reason})':
        '对局结束（{reason}）',
    'wartet, bis du im Match bist (Map manuell gewählt)':
        '等待你进入对局（地图为手动选择）',
    'Menü offen – Overlay pausiert':
        '菜单已打开，悬浮窗已暂停',
    'im Match':
        '对局中',
    'Ausblenden nach der Runde aus':
        '对局后隐藏已关闭',
    'Mauszeiger-Hinweis aus':
        '鼠标指针提示已关闭',
    'Mauszeiger-Hinweis ab dem nächsten Map-Banner':
        '鼠标指针提示从下一个地图横幅起生效',
    'Mauszeiger: –':
        '鼠标指针：–',
    'Mauszeiger sichtbar':
        '鼠标指针可见',
    'Mauszeiger verborgen':
        '鼠标指针隐藏',
    'Runde vorbei – wartet auf die nächste Map':
        '对局结束，正在等待下一张地图',
    'Automatische Erkennung ist aus':
        '自动识别已关闭',
    'DBD ist minimiert':
        'DBD 已最小化',
    'DBD gefunden ({w}×{h}) – warte auf Map-Banner':
        '已找到 DBD（{w}×{h}），正在等待地图横幅',
    'DBD nicht gefunden – Erkennung startet, sobald DBD läuft':
        '未找到 DBD，DBD 运行后开始识别',
    'Bildschirmaufnahme fehlgeschlagen: {error}':
        '屏幕捕获失败：{error}',
    'Aufnahme ist schwarz – DBD im Modus „Fenster-Vollbild“ betreiben':
        '捕获画面为黑色，请以“窗口化全屏”模式运行 DBD',
    'Fensteraufnahme nicht möglich, nutze Bildschirmaufnahme ({error})':
        '无法进行窗口捕获，改用屏幕捕获（{error}）',
    'DBD im Hintergrund – Fensteraufnahme aktiv: die Map wird auch erkannt, wenn andere Fenster darüber liegen.':
        'DBD 在后台，窗口捕获已启用：即使其他窗口遮挡也能识别地图。',
    'Rundenende-Erkennung für die gewählte Map ist jetzt aktiv.':
        '所选地图的对局结束检测现已启用。',
    'Mauszeiger war beim Map-Banner sichtbar – Menü-Erkennung per Mauszeiger ist für diese Runde aus.':
        '地图横幅出现时鼠标指针可见，本局通过鼠标指针检测菜单的功能已关闭。',
    'Map zuordnen':
        '分配地图',
    'Gelesen: „{text}“':
        '读取到：“{text}”',
    'Welche Map war das? Der Name wird künftig automatisch erkannt.':
        '这是哪张地图？从现在起将自动识别该名称。',
    'Bitte eine Map auswählen.':
        '请选择一张地图。',
    'Abbrechen':
        '取消',
    '„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).':
        '“{text}”现在被识别为 {map}（自己的分配）。',
    'zugeordnet: „{text}“':
        '已分配：“{text}”',
    'Der gelesene Text ist zu kurz.':
        '读取到的文字太短。',
    'Unbekannte Map.':
        '未知地图。',
    '„{text}“ ist schon der Name von {map}.':
        '“{text}”已经是 {map} 的名称。',
    'Kartenbild hinzufügen':
        '添加地图图片',
    'eigenes Bild':
        '自己的图片',
    'Kartenbild gespeichert: {path}':
        '地图图片已保存：{path}',
    'Eigenes Kartenbild für {map} gespeichert: {path}':
        '{map} 的自己的地图图片已保存：{path}',
    'wird ab jetzt automatisch erkannt.':
        '从现在起会被自动识别。',
    'Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.':
        '{map} 的自己的地图图片已删除，重新使用自带图片。',
    'Bitte den Namen der Map eingeben.':
        '请输入地图名称。',
    '„{name}“ gibt es schon ({map}) – dann „Bild einer vorhandenen Map ersetzen“ wählen.':
        '“{name}”已存在（{map}），请改选“替换现有地图的图片”。',
    'Noch kein Bild gewählt (PNG, JPG, WebP, GIF)':
        '尚未选择图片（PNG、JPG、WebP、GIF）',
    'Für welche Map?':
        '用于哪张地图？',
    'Ergebnis':
        '结果',
    'Eigenes Bild löschen':
        '删除自己的图片',
    'Speichern':
        '保存',
    'Bilder':
        '图片',
    'Kartenbild wählen':
        '选择地图图片',
    'Für diese Map lässt sich kein Bild speichern.':
        '无法为此地图保存图片。',
    'Erst ein Bild wählen.':
        '请先选择一张图片。',
    'Das ist kein lesbares Bild: {error}':
        '这不是可读取的图片：{error}',
    'Bild konnte nicht verarbeitet werden: {error}':
        '无法处理图片：{error}',
    'Speichern fehlgeschlagen: {error}':
        '保存失败：{error}',
    'Eigenes Bild für „{map}“ löschen?':
        '删除你为“{map}”设置的图片吗？',
    'Löschen fehlgeschlagen: {error}':
        '删除失败：{error}',
    'Bild wählen …':
        '选择图片…',
    'Bild einer vorhandenen Map ersetzen':
        '替换现有地图的图片',
    'Neue Map (fehlt im Programm)':
        '新地图（程序中缺少）',
    'Name':
        '名称',
    'Name so, wie er im Map-Banner steht – dann wird die Map automatisch erkannt.':
        '名称与地图横幅中显示的一致，这样地图就能被自动识别。',
    'Hintergrund entfernen (Dunkelblau und Graulila der Community-Karten) und Rand abschneiden':
        '去除背景（社区地图的深蓝色和灰紫色）并裁掉边框',
    'Ordner öffnen':
        '打开文件夹',
    'Animiertes GIF: wird unverändert übernommen.':
        'GIF 动图：原样使用。',
    'Wird gestartet …':
        '正在启动…',
    'Version {version}':
        '版本 {version}',
    'Lade Maps …':
        '正在加载地图…',
    'Bereite Overlay vor …':
        '正在准备悬浮窗…',
    'Baue Oberfläche …':
        '正在构建界面…',
    'Starte Erkennung …':
        '正在启动识别…',
    'Öffne Fenster …':
        '正在打开窗口…',
    'Fog Scout ist bereit.':
        'Fog Scout 已就绪。',
    'Automatische Erkennung':
        '自动识别',
    'Aufnahmen mit OBS':
        '用 OBS 录像',
    'Lobby-Meldung':
        '大厅通知',
    'Systemwerte im Spiel':
        '游戏内系统数值',
    '„Heute“ im Spiel':
        '游戏内“今日”',
    'Musik im Spiel':
        '游戏内音乐',
    'Spotify „Als nächstes“':
        'Spotify“接下来播放”',
    'YouTube-Upload':
        'YouTube 上传',
    '{name} eingeschaltet.':
        '{name} 已开启。',
    '{name} ausgeschaltet.':
        '{name} 已关闭。',
    'Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.':
        '对局开始时从横幅读取地图并显示地图。关闭：仅手动（扫描、选择地图）。“设置 → 识别”中有同一个复选框。',
    'OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'OBS 录制每一局：在地图横幅时开始，对局结束时停止。关闭：不开始新录像，也没有 F8 片段；正在进行的录像照常随对局结束。其他所有设置在“设置 → 录像”中。',
    'Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD nicht vorne ist“ bleiben unter Einstellungen → Meldungen.':
        'DBD 一找到大厅就播放声音并显示通知窗口。倒计时提醒和“仅当 DBD 不在前台时”仍在“设置 → 通知”中。',
    'Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.':
        '黑边中显示 CPU/GPU 温度、负载和内存的卡片。开启后它会回到上次所在的位置；位置和行在“悬浮窗 → 系统数值”中设置。',
    'Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.':
        '游戏内的“今日”卡片：对局数、游戏时长、平均击杀/逃脱、时钟。位置在“悬浮窗 → 今日”中设置。',
    'Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position und Aussehen unter Overlay → Musik.':
        '游戏内的“正在播放”音乐卡片（标题、艺术家、来自 Windows 媒体控件的封面）。位置和外观在“悬浮窗 → 音乐”中设置。',
    'Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → Verbindungen → Spotify.':
        '在音乐卡片上显示 Spotify 的“接下来播放”列表。客户端 ID 和登录在“设置 → 连接 → Spotify”中。',
    'Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → Verbindungen → YouTube.':
        '新片段（F8、编辑器）会自动上传到 YouTube。关闭：不再加入新的上传队列，队列中已有的会完成；对局仍可通过右键上传。“设置 → 连接 → YouTube”。',
    'Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.':
        '显示或隐藏故障排除工具：对局结束检测的实时状态、调试图片、扫描屏幕。',
    'Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein (F1–F12, Numpad, Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne ist). Esc bricht ab, Entf schaltet den Hotkey aus.':
        '点击后按下新的组合键：Ctrl/Alt + 按键，或单个按键（F1–F12、小键盘、Pause、Scroll Lock、Insert、Home、End、Page Up/Down，仅在 DBD 处于前台时有效）。Esc 取消，Delete 关闭此快捷键。',
    'Bild↑':
        'PgUp',
    'Bild↓':
        'PgDn',
    'Einfg':
        'Insert',
    'Pos1':
        'Home',
    'Ende':
        'End',
    'Rollen':
        'Scroll Lock',
    'Gilt nur, solange DBD im Vordergrund ist – DBD selbst bekommt {keys} dann nicht mehr (in DBD nicht belegt?).':
        '仅在 DBD 处于前台时有效，DBD 本身不再收到 {keys}（DBD 中未绑定？）。',
    'Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – weniger Sprachen, weniger Verwechslungen.':
        '识别此游戏语言中的地图名称。只勾选你使用的游戏语言，语言越少，混淆越少。',
    'Meldungen der Art „{category}“ im Log anzeigen.':
        '在日志中显示“{category}”消息。',
    'Karte ausblenden (die automatische Erkennung läuft weiter).':
        '隐藏地图（自动识别继续运行）。',
    'Karte wieder einblenden.':
        '重新显示地图。',
    'Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.':
        '识别对布局不确定，如有错误，请在此切换。',
    'Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II gibt es seit Patch 8.6.0 nur noch in Custom Games.':
        '切换到此地图的下一种布局（例如 Coal Tower ↔ Coal Tower II）。自 8.6.0 补丁起，II 及之后的布局只在自定义对局中出现。',
    'Test sofort beenden.':
        '立即结束测试。',
    'Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – an den eingestellten Stellen, auch ohne DBD. Nochmal drücken beendet den Test.':
        '在 10 秒内显示悬浮窗在对局中会显示的所有内容：地图、系统数值、“今日”和音乐（没有数据时使用示例值），各在其位置上，没有 DBD 也可以。再按一次结束测试。',
    'Verschieben beenden.':
        '停止移动。',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die automatische Erkennung das Banner verpasst hat.':
        '立即在整个屏幕上搜索地图或领域名称，以防自动识别漏掉了横幅。',
    'Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon eingetragen, der Hintergrund wird automatisch entfernt.':
        '为这张未知地图创建你自己的地图图片：名称和领域已填好，背景会自动去除。',
    'Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal zuordnen – danach wird er automatisch erkannt.':
        '读取到的名称属于现有地图（例如拼写不同）？分配一次即可，之后会自动识别。',
    'Hinweis ausblenden.':
        '隐藏此提示。',
    'Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map anlegen. Rand und Hintergrund werden automatisch entfernt.':
        '为地图选择你自己的图片：替换现有图片或创建新地图。边框和背景会自动去除。',
    'Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).':
        '将位置恢复为“自动”（在超宽屏上位于左侧黑边内）。',
    'Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.':
        '在宽屏显示器上，地图保持在它所在的黑边内，必要时会缩小。放在游戏画面中间时没有限制。游戏画面两侧没有黑边时（16:9，例如 1920×1080），黑边选项显示为灰色。',
    'Karte ausblenden, solange ein anderes Fenster (Browser, Discord …) im Vordergrund ist.':
        '当其他窗口（浏览器、Discord…）位于前台时隐藏地图。',
    'Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder tragen den Namen schon selbst.':
        '在地图上方额外显示一行名称，大多数地图图片本身已显示名称。',
    'Zeit seit dem Einblenden der Karte, gross unter der Karte.':
        '地图出现以来的时间，以大字显示在地图下方。',
    'Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen Spielszenen.':
        '关闭：地图放在深色矩形上，在明亮的游戏场景上更易阅读。',
    'Liest das Map-Banner am Match-Anfang und blendet die passende Karte ein. Aus: Map nur von Hand wählen.':
        '对局开始时读取地图横幅并显示对应的地图。关闭：仅手动选择地图。',
    'Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).':
        '对局后隐藏地图（结算界面、大厅、加载界面、DBD 关闭）。',
    'Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach wieder.':
        '游戏中鼠标指针可见时（ESC 菜单）地图消失，之后再出现。',
    'Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im Hintergrund ist.':
        '像 OBS 一样进行窗口捕获：即使 DBD 被遮挡也能识别横幅。仅在 DBD 处于后台时。',
    'Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – nur zur Fehlersuche, kostet Speicherplatz.':
        '将读取的横幅和对局的小图保存到 debug/ 文件夹，仅用于故障排除，会占用磁盘空间。',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.':
        '立即在整个屏幕上搜索地图或领域名称。',
    'Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die Zwischenablage – zum Weitergeben bei Problemen.':
        '将技术信息（窗口、悬浮窗、最近的对局结束检查）复制到剪贴板，出现问题时可提供给他人。',
    'Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).':
        '测量到所有 AWS 区域的延迟（Amazon GameLift 的 UDP 信标）。',
    'Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei ein (fragt nach Administratorrechten).':
        '仅允许所选区域，将其他区域添加到 Windows hosts 文件（会请求管理员权限）。',
    'Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder erlaubt.':
        '从 hosts 文件中移除本程序的条目，重新允许所有区域。',
    'Log-Anzeige leeren (die Log-Datei bleibt).':
        '清空日志视图（日志文件保留）。',
    'Öffnet fogscout.log mit allen Details.':
        '打开包含所有详细信息的 fogscout.log。',
    'Dunkle oder helle Darstellung des Steuerfensters.':
        '控制窗口的深色或浅色外观。',
    'Alle Hotkeys auf die Voreinstellung zurücksetzen.':
        '将所有快捷键重置为默认值。',
    'Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.':
        '最小化时将窗口隐藏到通知区域；双击图标可恢复。',
    'Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie überschrieben.':
        '通过快捷方式启动时从 GitHub 获取最新版本。你自己的修改永远不会被覆盖。',
    'Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt gemeldet).':
        '删除所有自己的地图分配（这些名称将重新被报告为未知）。',
    'Öffnet den Ordner mit den mitgelieferten Kartenbildern.':
        '打开包含自带地图图片的文件夹。',
    'PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.':
        '选择 PNG、JPG、WebP 或 GIF，例如带背景的原图。',
    'Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses Layouts). Löschen stellt das Original wieder her.':
        '你的图片将替换这张地图（或这种布局）的自带图片。删除后恢复原图。',
    'Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist wie im Map-Banner.':
        '创建一张新地图。如果名称与地图横幅中的写法一致，它就会被识别。',
    'Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.':
        '打开包含你自己地图图片的 user_maps 文件夹。',
    'Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.':
        '删除你为所选地图设置的图片，重新使用自带图片。',
    'Bild umwandeln und speichern; die Karte wird sofort angezeigt.':
        '转换并保存图片；地图会立即显示。',
    'Schliessen, ohne etwas zu ändern.':
        '关闭且不做任何更改。',
    'Macht Dunkelblau (#282a42) und Graulila (#535781) der Community-Karten transparent, schneidet den gleichfarbigen Rand ab und bringt das Bild auf 1280 px Höhe.':
        '将社区地图的深蓝色（#282a42）和灰紫色（#535781）设为透明，裁掉同色边框，并将图片缩放到 1280 像素高。',
    '? unsicher – {keys} = falsch':
        '? 不确定 – {keys} = 错误',
    'Falsch erkannt':
        '地图错误',
    'Stimmt':
        '正确',
    'Unsicher erkannt: {map} (gelesen „{name}“)':
        '识别不确定：{map}（读取到“{name}”）',
    'Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder „Falsch erkannt“.':
        '识别不确定：{map}，读取到“{name}”，匹配度 {fit}。如有错误：{keys} 或“地图错误”。',
    '{map} bestätigt.':
        '{map} 已确认。',
    'Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet.':
        '没有可丢弃的内容：当前没有显示自动识别的地图。',
    'Verworfen: {map} – die Runde wird nicht gezählt.':
        '已丢弃：{map}，该对局不计入。',
    'Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).':
        '识别的地图错误：隐藏地图，重置计时器，该对局不计入。在游戏中也可用快捷键操作（默认 Ctrl+Alt+X）。',
    'Die Map stimmt – Hinweis „unsicher“ ausblenden.':
        '地图正确，隐藏“不确定”提示。',
    'als falsch verworfen':
        '作为错误识别已丢弃',
    'Ping {ms} ms':
        '延迟 {ms} 毫秒',
    'Ø Kills':
        '平均击杀',
    '4K':
        '4 杀',
    'Entkommen':
        '逃脱',
    'entkommen':
        '逃脱',
    'tot':
        '死亡',
    'aufgegeben':
        '放弃',
    'verlassen':
        '离开',
    'Stats-Seite öffnen, wenn DBD beendet wird':
        '关闭 DBD 时打开统计页面',
    'Stats-Seite öffnen':
        '打开统计页面',
    '⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden („Diagnose kopieren“).':
        '⚠ 统计页面上有未知状态：{list}，未计入。请报告（“复制诊断信息”）。',
    '⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die letzten 30. Seite öfter öffnen.':
        '⚠ 存在缺口：{start} 到 {end} 之间的比赛可能缺失，该页面只显示最近 30 场。请更频繁地打开该页面。',
    '⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.':
        '⚠ {n} 次与识别结果不同的地图，最近一次 {when}：识别为 {ours}，页面显示 {theirs}。',
    "⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf „Skript installieren“ klicken und in Tampermonkey bestätigen.":
        "⚠ 用户脚本已过时（版本 {old}，当前 {new}），请在“在浏览器中设置”处点击“安装脚本”，并在 Tampermonkey 中确认。",
    'Stats-Seite konnte nicht geöffnet werden: {error}':
        '无法打开统计页面：{error}',
    'DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches.':
        'DBD 已关闭，统计页面已打开；用户脚本会保存比赛数据。',
    'Userscript nicht gefunden: {error}':
        '未找到用户脚本：{error}',
    'Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen (Strg+A, Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.':
        '用户脚本已复制到剪贴板。在 Tampermonkey 中：“添加新脚本” → 替换全部内容（Ctrl+A、Ctrl+V） → 保存。然后打开 stats.deadbydaylight.com 并登录。',
    'Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.':
        '官方比赛数据：读取了 {n} 场比赛，{new} 场新比赛，文件已删除。',
    'Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite zeigt nur die letzten 30).':
        '官方比赛数据：{start} 到 {end} 之间的比赛可能缺失（该页面只显示最近 30 场）。',
    '{name} gelesen, aber nicht gelöscht: {error}':
        '已读取 {name}，但未删除：{error}',
    '{name} ist keine Match-Datei von Fog Scout – bleibt liegen.':
        '{name} 不是 Fog Scout 比赛文件，未做处理。',
    'Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. Bitte melden.':
        '统计页面上有未知状态：“{status}”，未计入击杀/逃脱。请报告。',
    'Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie während DBD läuft.':
        '当你在至少一局后关闭 DBD 时，程序会在浏览器中打开 stats.deadbydaylight.com。用户脚本随后会保存最近 30 场比赛；程序读取后删除该文件。DBD 运行期间绝不会这样做。',
    'Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, alles ersetzen und speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – keine Konto- oder Login-Daten – und schickt nichts irgendwohin.':
        '将用户脚本复制到剪贴板。在 Tampermonkey 中“添加新脚本”，替换全部内容并保存。它只读取页面自己加载的比赛列表，不读取账号或登录数据，也不向任何地方发送内容。',
    'Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches gleich danach an.':
        '立即打开 stats.deadbydaylight.com。已安装用户脚本时，比赛数据随后就会到达。',
    'Vom Programm erkannt: {seen} von {n} ({share})':
        '程序识别到：{n} 场中的 {seen} 场（{share}）',
    'Nicht erkannt (oder das Programm lief nicht): {list}':
        '未识别到（或程序未运行）：{list}',
    'Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = später)':
        '检测到的对局结束：与页面上的结束时间相比，中位数 {off}（{n} 局；+ = 较晚）',
    '{n} Mio.':
        '{n}M',
    'Ø BP':
        '平均血点',
    '{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.':
        '{n} 场比赛与对局重叠，只计入对局。',
    '✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '✓ {n} 次未检测到对局结束，但已按统计页面上的时长计入。',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, Escapes und Bloodpoints laut stats.deadbydaylight.com, sobald eine Runde dort zugeordnet ist.':
        '从地图横幅到对局结束的对局（1 分钟起），仅保存在本地。一旦对局与 stats.deadbydaylight.com 上的比赛关联，就会显示其中的击杀、逃脱和血点。',
    '{n}× Abandon':
        '{n} 次放弃',
    'Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer wählen, „Zuordnen“ – gilt auch rückwirkend.':
        '某个服装或新杀手以其自身名称显示？选中该行，选择杀手，点击“分配”，过去的对局也会适用。',
    'Abgleich mit der Stats-Seite':
        '与统计页面核对',
    'Noch keine offiziellen Daten.':
        '尚无官方数据。',
    'sofort':
        '即时',
    'HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.':
        'HWiNFO 未运行：缺少 CPU 温度、CPU 功耗和 FPS。',
    'Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in dieser Runde.':
        '系统数值：HWiNFO 未运行，本局缺少 CPU 温度、CPU 功耗和 FPS。',
    'Vorwoche {value}':
        '上周 {value}',
    '{n} Pkt.':
        '{n} 分',
    'Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.':
        '本周一至今与上周（周一至周日）对比；自定义对局和刷分不计入。',
    'Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).':
        '备份：{files} 已复制到 {folder}/（保留最近 {n} 份副本）。',
    '{n} Dateien, zuletzt {day}':
        '{n} 个文件，最新 {day}',
    '1 Datei, zuletzt {day}':
        '1 个文件，最新 {day}',
    'behalten (nie aufgeräumt)':
        '已保留（从不清理）',
    'wartet auf den YouTube-Upload':
        '等待上传到 YouTube',
    'auf YouTube':
        '已上传到 YouTube',
    'Karte im Spiel':
        '游戏中的地图',
    'OBS läuft nicht, oder sein WebSocket-Server ist aus':
        'OBS 未运行，或其 WebSocket 服务器已关闭',
    'OBS antwortet nicht':
        'OBS 没有响应',
    'OBS hat die Verbindung getrennt':
        'OBS 关闭了连接',
    'noch keine':
        '暂无',
    'Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}':
        '每天将 rounds.jsonl 和 official.jsonl 复制到 {folder}/（仅在有更改时，每个文件保留最近 {n} 份副本；“删除所有对局”前会再复制一份）：{state}',
    'Verstanden':
        '知道了',
    'Offizielle Match-Daten':
        '官方比赛数据',
    "1. Tampermonkey im Browser installieren (Chrome/Edge: in den Details der Erweiterung „Allow User Scripts“ einschalten).\n2. „Skript installieren“ klicken und in Tampermonkey bestätigen. Oder „Skript kopieren“ und dort als neues Skript einfügen und speichern.\n3. Auf stats.deadbydaylight.com anmelden.\nBeim Öffnen der Seite kommen neue Matches von selbst dazu (die letzten 30).":
        "1. 在浏览器中安装 Tampermonkey（Chrome/Edge：在扩展详情中开启“Allow User Scripts”）。\n2. 点击“安装脚本”，并在 Tampermonkey 中确认。或者点击“复制脚本”，在那里粘贴为新脚本并保存。\n3. 登录 stats.deadbydaylight.com。\n打开页面时会自动添加新的比赛（最近 30 场）。",
    'Alle Matches neu speichern':
        '重新保存所有比赛',
    'Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn keines neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.':
        '打开统计页面，让用户脚本再次保存最近 30 场比赛，即使没有新比赛，适用于重新安装后或文件丢失时。',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "统计页面将在浏览器中打开。用户脚本（版本 {n} 或更新）会再次保存最近 30 场比赛，即使没有新比赛；程序会立即读取，已知的比赛只计一次。如果没有生成文件：浏览器的控制台（F12）会显示脚本是否在运行。较旧的用户脚本：请先点击“安装脚本”。",
    'Verlauf':
        '趋势',
    'Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer Säule zeigt Wert und Anzahl der Runden.':
        '仅包含与统计页面上的比赛关联的对局。将鼠标悬停在柱上可查看其数值和对局数。',
    'Killer – Ø Kills {per}':
        '杀手 – 平均击杀{per}',
    'Survivor – entkommen {per}':
        '幸存者 – 逃脱{per}',
    'pro Stunde':
        '（每小时）',
    'pro Tag':
        '（每天）',
    'pro Woche':
        '（每周）',
    'KW {n}':
        '第 {n} 周',
    '{when}: Ø {kills} Kills · {n} Runden':
        '{when}：平均 {kills} 击杀 · {n} 局',
    '{when}: {share} entkommen · {n} Runden':
        '{when}：{share} 逃脱 · {n} 局',
    'Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.':
        '此筛选范围内没有带官方数据的杀手对局。',
    'Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.':
        '此筛选范围内没有带官方数据的幸存者对局。',
    'Ø {kills} Kills':
        '平均 {kills} 击杀',
    '{share} entkommen':
        '{share} 逃脱',
    'Meldung, wenn Match-Daten eingelesen und gelöscht wurden':
        '读取并删除比赛数据后通知',
    'Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange DBD im Vordergrund ist. Im Log steht es immer.':
        '在右下角短暂显示读取了多少场比赛以及文件已删除，DBD 在前台时不显示。日志中始终有记录。',
    '{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.':
        '读取了 {n} 场比赛，其中 {new} 场是新的。文件已删除。',
    '{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.':
        '已读取 {name}，但无法删除，详见日志。',
    'Links oben (über der Karte)':
        '左上（地图上方）',
    'Rechts oben':
        '右上',
    'GPU: {name}':
        'GPU：{name}',
    'GPU: keine NVIDIA-Karte gefunden':
        'GPU：未找到 NVIDIA 显卡',
    'CPU-Temperatur: aus HWiNFO':
        'CPU 温度：来自 HWiNFO',
    'Systemwerte (CPU/GPU-Temperatur, Auslastung, VRAM, RAM)':
        '系统数值（CPU/GPU 温度、负载、VRAM、RAM）',
    'nach Map':
        '按地图',
    'nach Killer':
        '按杀手',
    'GPU Ø °C':
        'GPU 平均 °C',
    'GPU max':
        'GPU 最高',
    'CPU Ø °C':
        'CPU 平均 °C',
    'CPU max':
        'CPU 最高',
    'GPU Ø Last':
        'GPU 平均负载',
    'Ø Watt':
        '平均瓦数',
    'Noch keine Systemwerte in dieser Auswahl (Tab Overlay → Systemwerte einschalten).':
        '此筛选范围内尚无系统数值（“悬浮窗”选项卡 → 开启系统数值）。',
    'GPU DROSSELT (TEMP.)':
        'GPU 降频（温度）',
    'GPU DROSSELT (HW)':
        'GPU 降频（硬件）',
    'Hotspot max {v} °C':
        '热点最高 {v} °C',
    'Hotspot max':
        '热点最高',
    'GPU-Temperatur – Ø {per}':
        'GPU 温度 – 平均{per}',
    'Noch keine GPU-Temperaturen in dieser Auswahl.':
        '此筛选范围内尚无 GPU 温度。',
    '{when}: Ø {avg} °C · max {max} °C · {n} Runden':
        '{when}：平均 {avg} °C · 最高 {max} °C · {n} 局',
    'Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief (nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen HWiNFO.':
        '仅包含开启了系统数值显示的对局。降频：GPU 因过热或硬件原因变慢的秒数（仅 NVIDIA）。“–”：未记录，CPU 温度和 FPS 需要 HWiNFO。',
    'Eigene Position (mit der Maus verschieben)':
        '自定义位置（用鼠标拖动）',
    'SYSTEMWERTE':
        '系统数值',
    'Direkt über der Karte (wandert mit)':
        '紧贴地图上方（随地图移动）',
    'Schriftgrösse':
        '字号',
    'Übersicht':
        '概览',
    'Aktuelle Map':
        '当前地图',
    'Rundenzeit':
        '对局时间',
    'läuft':
        '进行中',
    'letzte Runde':
        '上一局',
    '4K: {n} von {total}':
        '4 杀：{total} 局中 {n} 局',
    '{n} Survivor-Runden':
        '{n} 局幸存者对局',
    '{n} normal':
        '{n} 局普通',
    '{n} Farming-Runden · Ø {bp} BP':
        '{n} 局刷分对局 · 平均 {bp} 血点',
    'Spielzeit heute: {time}':
        '今日已玩：{time}',
    'Systemwerte sind aus (Tab Overlay → Systemwerte).':
        '系统数值已关闭（“悬浮窗”选项卡 → 系统数值）。',
    'Systemwerte gibt es nur unter Windows.':
        '系统数值仅在 Windows 上可用。',
    'Erscheinen, sobald DBD läuft.':
        'DBD 运行后即会显示。',
    'OK':
        '确定',
    '4 Kills · leer = weniger als {n} Runden':
        '4 杀 · 空白 = 少于 {n} 局',
    'Killer × Map – Ø Kills laut Stats-Seite':
        '杀手 × 地图 – 来自统计页面的平均击杀',
    'Maps – am häufigsten gespielt':
        '地图 – 最常玩',
    'Median {time}':
        '中位数 {time}',
    'Noch keine Killer-Runde mit Ergebnis von der Stats-Seite.':
        '尚无带统计页面结果的杀手对局。',
    '{map} · {killer}: Ø {kills} Kills ({n} Runden)':
        '{map} · {killer}：平均 {kills} 击杀（{n} 局）',
    '{n} Matches':
        '{n} 场比赛',
    '{time} gespielt':
        '已玩 {time}',
    'Ø Bloodpoints':
        '平均血点',
    'Ø Rundendauer':
        '平均对局时长',
    'Anzeigen':
        '显示',
    'Kartenbild nicht lesbar: {error}':
        '无法读取地图图片：{error}',
    'Keine Map gewählt':
        '未选择地图',
    'Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match wieder.':
        '立即在悬浮窗中显示所选地图，下一场对局时由识别功能重新接管。',
    'Ziehen, um den Kasten zu verschieben':
        '拖动以移动此框',
    'Anordnung zurücksetzen':
        '重置排列',
    'Die Kästen der Seiten lassen sich am Griff rechts im Titel verschieben.':
        '各页面的框可以通过其标题右侧的手柄移动。',
    'Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die Navigation links wieder in die ursprüngliche Reihenfolge.':
        '将所有页面的框、选项卡行（统计、悬浮窗）和左侧导航恢复为原始顺序。',
    'Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der du Dead by Daylight spielst (mehrere gehen).':
        '对局开始时，程序会从画面中读取地图名称。请勾选你玩 Dead by Daylight 时使用的语言（可多选）。',
    'Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.':
        '对局开始时地图会自动出现，对局结束后消失。“自动”会将它放在游戏画面旁的黑边中（超宽屏）或 DBD 窗口旁边。',
    'Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle Tasten findest du später unter Einstellungen.':
        '最重要的按键：点击一个进行更改，然后按下新的组合键。所有按键之后都可在“设置”中找到。',
    'Einrichtung starten':
        '开始设置',
    'Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position und die wichtigsten Tasten.':
        '再次打开首次启动时的设置：游戏语言、悬浮窗位置和最重要的按键。',
    'Suchen (Strg+F)':
        '搜索（Ctrl+F）',
    'Strg+F':
        'Ctrl+F',
    'Suchen: Einstellung, Seite, Map, Aktion, Runde …':
        '搜索：设置、页面、地图、操作、对局…',
    'Pfeiltasten wählen · Enter öffnen · Strg+Enter im Spiel bzw. die Aufnahme · Esc schliesst':
        '方向键选择 · Enter 打开 · Ctrl+Enter 在游戏或录像中打开 · Esc 关闭',
    'Aktionen':
        '操作',
    'Seiten':
        '页面',
    'Vorschlag von {ki}':
        '{ki} 的建议',
    'Enter':
        'Enter',
    'Strg+Enter':
        'Ctrl+Enter',
    '{ki} fragen: „{q}“':
        '问 {ki}：“{q}”',
    'Schickt nur die Frage und die Namen der Einstellungen an {ki}':
        '只将问题和设置名称发送给 {ki}',
    '{ki} denkt nach …':
        '{ki} 正在思考…',
    '{ki} hat nichts Passendes gefunden.':
        '{ki} 没有找到合适的内容。',
    '{ki} hat die Frage abgelehnt.':
        '{ki} 拒绝了这个问题。',
    '{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen.':
        '{ki}：回答被截断 – 请把问题问得更具体后重试。',
    '{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen.':
        '{ki} 目前负载过高 – 请几分钟后重试。',
    '{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht unterstützt.':
        '{ki} 未接受该请求 – 请求过大或所选模型不支持。',
    'Annahmen':
        '假设',
    'Anzahl':
        '数量',
    'Anzahl = {what}':
        '数量 = {what}',
    'Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).':
        '杀手使发电机损失 {lost} 点充能（回退事件：{events}）。',
    'Diminishing Returns anwenden':
        '应用收益递减',
    'Ein Generator, Survivor 1 allein':
        '一台发电机，逃生者 1 单独',
    'Ein Generator, {n} Survivor':
        '一台发电机，{n} 名逃生者',
    'Fünf Generatoren, alle zusammen':
        '五台发电机，全员一起',
    'Fünf Generatoren, jeder allein':
        '五台发电机，各自单独',
    'Killer kommt bei':
        '杀手到来时的进度',
    'Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).':
        '应用收益递减：{on} · 不应用：{off}（一台发电机，全员，无杀手）。',
    'Rechner':
        '计算器',
    'Situation':
        '情况',
    'Survivor {n}':
        '逃生者 {n}',
    'S{n}: {v} c/s':
        'S{n}: {v} c/s',
    'Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}':
        '技能检定失败损失（发电机进度占比）：{odds}',
    'Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}':
        '完美技能检定增加（发电机进度占比，平均）：{odds}',
    'Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}':
        '每次成功的技能检定额外增加（发电机进度占比，平均）：{odds}',
    'Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}':
        '每秒技能检定概率（含所选技能）：{odds}',
    'Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}':
        '修理速度（每秒充能，基础值 1）：{speeds}',
    'Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach jedem Patch zu prüfen. Nicht berechnet: {names}.':
        '数值来自 Dead by Daylight Wiki（deadbydaylight.wiki.gg，截至 {date}），每次补丁后需核对。未计算：{names}。',
    'mit Killer':
        '有杀手',
    'ohne Killer':
        '无杀手',
    'verletzte, sterbende oder aufgehängte Survivor':
        '受伤、倒地或被挂钩的逃生者',
    'Tokens (Haken an anderen als der Obsession)':
        '标记（挂钩非痴迷对象的次数）',
    'neu entzündete Totems':
        '重新点燃的图腾',
    '1 = die Survivor sind im Terrorradius':
        '1 = 逃生者处于恐惧范围内',
    'Kicks mit aktivem Perk (20 % statt 5 %)':
        '技能生效时的踢击（20 % 而非 5 %）',
    'Haken, die diesen Generator treffen':
        '影响这台发电机的挂钩次数',
    'Downs per Basisangriff in 32 m um diesen Generator':
        '在这台发电机 32 米内用普通攻击击倒的次数',
    'Downs, während dieser Generator markiert ist':
        '这台发电机被标记期间的击倒次数',
    'Einsätze auf diesen Generator':
        '对这台发电机使用的次数',
    'Tokens beim ersten Kick':
        '第一次踢击时的标记数',
    'so oft wird dieser Generator blockiert':
        '这台发电机被封锁的次数',
    'erste Haken (1–3)':
        '首次挂钩（1–3）',
    '1 = dieser Generator ist am Start blockiert':
        '1 = 这台发电机在开局被封锁',
    'An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. Aus: alle Boni zählen voll – zum Vergleich.':
        '开启（与 9.6.0 补丁后的游戏一致）：多个速度加成中最大者全额生效，第二个减半，第三个四分之一，第四个八分之一。关闭：所有加成全额生效，用于比较。',
    'Eingerechnet: {what}.':
        '已计入：{what}。',
    'Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln.':
        '踢击次数和每个杀手技能的数量按每台发电机单独计算。',
    '+{p} % Tempo':
        '速度 +{p} %',
    '+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert':
        '至少有一名其他逃生者一起修理时速度 +{p} %',
    '+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort':
        '发电机旁每多一名逃生者速度 +{p} %（最多 {max} %），对在场所有人生效',
    '+{p} % Tempo für alle am Generator; er regressiert halb so schnell':
        '发电机旁所有人速度 +{p} %；回退速度减半',
    '+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator':
        '共同修好一台发电机后 {s} 秒内所有人速度 +{p} %',
    'jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)':
        '每次连续的完美技能检定使奖励增加 {p} %（最多 {n} 个标记）',
    'Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        '技能检定更频繁：每秒触发几率 +{p} 个百分点',
    'Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde':
        '发电机旁所有人的技能检定更频繁：每秒触发几率 +{p} 个百分点',
    'Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        '幸存者的技能检定更频繁：每秒触发几率 +{p} 个百分点',
    'ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr':
        '技能检定失败使逃生者多损失 {p} % 进度',
    'ein verfehlter Skill Check kostet {p} % Fortschritt mehr':
        '技能检定失败多损失 {p} % 进度',
    'jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)':
        '其他人每次成功的技能检定平均增加 +{p} % 进度（d20）',
    'ein verfehlter Skill Check kostet {p} % weniger Fortschritt':
        '技能检定失败少损失 {p} % 进度',
    '+{p} Prozentpunkte Skill-Check-Chance je Token':
        '每个标记技能检定几率 +{p} 个百分点',
    'jeder Generator braucht {v} Ladungen weniger':
        '每台发电机所需充能减少 {v}',
    'ein Generator braucht {v} Ladungen weniger':
        '一台发电机所需充能减少 {v}',
    '−{p} % Tempo je Anzahl (höchstens {max} %)':
        '每计数一次速度 −{p} %（最多 {max} %）',
    '−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)':
        '第一个速度 −{first} %，之后每个 −{p} %（最多 {max} %）',
    'ein Kick nimmt {total} % statt {base} %':
        '一次踢击扣除 {total} % 而非 {base} %',
    'ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %':
        '一次踢击多扣 {p} %；回退速度在 {s} 秒内从 {a} % 升至 {b} %',
    'Regression mit {p} % für {s} s nach dem Kick':
        '踢击后 {s} 秒内回退速度为 {p} %',
    'Regression mit {p} %, solange niemand repariert':
        '无人修理时回退速度为 {p} %',
    'nimmt dem Generator sofort {p} %':
        '立即扣除发电机 {p} %',
    'der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token':
        '第一次踢击每个标记多扣 {p} %，并每个标记封锁 {s} 秒',
    'blockiert den Generator {s} s':
        '封锁发电机 {s} 秒',
    '{p} % bei {n}':
        '达到 {n} 时为 {p} %',
    '+{p} % Tempo, bis {n} Ladungen übertragen sind':
        '速度 +{p} %，直到转移 {n} 点充能',
    'Noch kein Perk gewählt.':
        '尚未选择技能。',
    'Was die gewählten Perks tun':
        '所选技能的效果',
    'Rechner zurücksetzen':
        '重置计算器',
    'Leert alle Builds und setzt die Annahmen auf die Startwerte.':
        '清空所有配装，并将假设恢复为初始值。',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.':
        '从地图横幅到回合结束的回合（1 分钟起），仅保存在本机。',
    ' für Survivor {n}':
        '（逃生者 {n}）',
    'Andere heilen':
        '治疗他人',
    'Aufheben und Ablegen':
        '扛起与放下',
    'Aufhängen':
        '挂上钩子',
    'Aufschlüsselung':
        '明细',
    'Ausgangstor öffnen':
        '开启大门',
    'Bedingung':
        '条件',
    'Befreien':
        '救下钩子',
    'Bester nächster Perk':
        '最佳的下一个技能',
    'Bewegung (Haste, Hindered)':
        '移动（Haste、Hindered）',
    'Build A':
        '配装 A',
    'Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt ist (− = jetzt schneller bzw. kürzer).':
        '已记住配装 A：“配装 A”和“差值”两列将它显示在当前选择旁边（− = 现在更快或更短）。',
    'Ducken':
        '蹲行',
    'Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder weitere am selben Generator kostet alle 15 % Tempo.':
        '一台发电机需要 90 点充能，一名逃生者每秒提供 1 点；同一台发电机每多一人，所有人的速度降低 15 %。',
    'Erholen am Boden (bis 95 %)':
        '倒地自我恢复（至 95 %）',
    'Fenster, langsam':
        '窗户，慢速',
    'Fenster, mittel':
        '窗户，中速',
    'Fenster, schnell':
        '窗户，快速',
    'Fenster-Vault':
        '翻窗',
    'Gehen':
        '行走',
    'Generator beschädigen':
        '破坏发电机',
    'Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – gerechnet wird wie bei Aktionen (Annahme).':
        '速度单位为 m/s。Haste 与 Hindered 同时存在时，维基没有给出单独的公式——按动作的规则计算（假设）。',
    'Grundwert':
        '基础值',
    'Haken (Befreien, Sabotieren)':
        '钩子（救人、破坏）',
    'Haken sabotieren':
        '破坏钩子',
    'Heilen und Erholen':
        '治疗与恢复',
    'Hex-Totem segnen':
        '祝福 Hex 图腾',
    'Item':
        '道具',
    'Killer mit 3,85 m/s':
        '3.85 m/s 的杀手',
    'Killer mit 4,4 m/s':
        '4.4 m/s 的杀手',
    'Killer mit 4,6 m/s':
        '4.6 m/s 的杀手',
    'Killer: Aktionen':
        '杀手：动作',
    'Killer: Bewegung':
        '杀手：移动',
    'Killer: Erholung nach Angriffen':
        '杀手：攻击后的恢复',
    'Kriechen':
        '爬行',
    'Tokens des Perks':
        '该技能的标记数',
    'Mit Diminishing Returns: {on} · ohne: {off} ({what}).':
        '应用收益递减：{on} · 不应用：{off}（{what}）。',
    'Nach einem Fehlschlag':
        '攻击落空后',
    'Nach einem Treffer':
        '命中后',
    'Nennwert':
        '标称值',
    'Noch kein Perk gewählt, der in diesem Bereich wirkt.':
        '尚未选择在此范围内生效的技能。',
    'Palette oder Wand zerstören':
        '破坏木板或墙壁',
    'Palette, langsam':
        '木板，慢速',
    'Palette, schnell':
        '木板，快速',
    'Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.':
        '技能图片：放在数据文件夹的“{folder}”文件夹中的自有图片（PNG 或 WebP，以技能名命名）会在下次启动后显示在选择列表中。',
    'Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen':
        '组合技能，计算收益递减后的实际效果',
    'Quelle':
        '来源',
    'Rennen':
        '奔跑',
    'Reparieren (Generatoren)':
        '修理（发电机）',
    'Sich selbst heilen (Med-Kit)':
        '自我治疗（医疗包）',
    'Spind durchsuchen':
        '搜查柜子',
    'Sterbende aufheben':
        '救起倒地者',
    'Survivor im Team':
        '队伍中的逃生者',
    'Tempo {p} %':
        '速度 {p} %',
    'Tore mit Strom':
        '大门通电',
    'Totem reinigen':
        '净化图腾',
    'Totem segnen':
        '祝福图腾',
    'Totems, Truhen, Tore':
        '图腾、箱子、大门',
    'Tragen':
        '扛人',
    'Truhe öffnen':
        '开启箱子',
    'Unterschied':
        '差值',
    'Vaults (Fenster, Paletten)':
        '翻越（窗户、木板）',
    'Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.':
        '忘记配装 A；表格重新只显示当前选择。',
    'Vergleich beenden':
        '结束比较',
    'Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch 9.6.0). Boni werden addiert, Mali multipliziert.':
        '作用于同一项的多个加成（或减益）中，最大的全额计算，第二个计一半，第三个计 25 %，第四个计 12.5 %，其余各计 5 %（自 9.6.0 补丁起）。加成相加，减益相乘。',
    'Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da.':
        '每个动作的用时；维基没有基础值的只显示速度。',
    'alle':
        '全部',
    'die Hälfte':
        '一半',
    'ein Generator, alle zusammen: {a} → {b}':
        '一台发电机，全员一起：{a} → {b}',
    'eine':
        '一个',
    'gesund':
        '健康',
    'höchstens {p}':
        '最多 {p}',
    'im Boon-Bereich':
        '在 Boon 范围内',
    'im Terrorradius':
        '在恐惧范围内',
    'in Reichweite':
        '在范围内',
    'mit der Obsession':
        '与痴迷对象',
    'nach Auslösung':
        '触发后',
    'nach einer Befreiung':
        '救人后',
    'solange das Hex-Totem steht':
        'Hex 图腾存在期间',
    'verletzt':
        '受伤',
    'wirkt mit':
        '实际生效',
    'zu {k}. am Generator: ×{c}':
        '{k} 人修同一台：×{c}',
    'zählt zu':
        '计入',
    '{n} Hakenstufen':
        '{n} 个上钩阶段',
    '{n} Survivor am Leben':
        '{n} 名逃生者存活',
    '{n} verletzt, sterbend oder am Haken':
        '{n} 人受伤、倒地或被挂',
    '{n} Tokens':
        '{n} 个标记',
    '{side}: kein freier Platz im Build.':
        '{side}：配装中没有空位。',
    '{side}: kein weiterer Perk ändert hier etwas.':
        '{side}：没有其他技能能在此产生变化。',
    '{s} s lang':
        '持续 {s} 秒',
    'Tempo (relativ)':
        '相对速度',
    '+{n} Ladungen im Werkzeugkasten':
        '工具箱充能 +{n}',
    '+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)':
        '使用工具箱时速度 +{p} %（附加品：全额计算）',
    'Add-on: 100 %':
        '附加品：100 %',
    'Add-ons':
        '附加品',
    'Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).':
        '条件型技能按已生效计算（例如 Resilience = 受伤，Hope = 大门通电）；条件见明细。工具箱在修理和破坏钩子时生效，医疗包在治疗时生效；附加品全额计算（不受收益递减影响）。',
    'Grundgeschwindigkeit':
        '基础速度',
    'keine regulären Skill Checks, solange der Werkzeugkasten läuft':
        '工具箱使用期间不出现常规技能检定',
    '+ {n} weitere':
        '+ 另外 {n} 项',
    'Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '更新已锁定：OBS 正在录制——重启会结束录制。请先停止录制，然后再次点击“更新并重启”。',
    'Ohne berechenbare Wirkung: {names}.':
        '无可计算效果：{names}。',
    '1 = die Survivor leiden nach dem Heilen unter dem Effekt':
        '1 = 逃生者在被治愈后受到该效果影响',
    'nur {name} zählt':
        '仅 {name} 计入',
    'Tokens':
        '标记',
    '{ki} hat unverständlich geantwortet.':
        '{ki} 给出的回答无法读取。',
    '{ki} ist nicht erreichbar – keine Internetverbindung?':
        '无法连接到 {ki}，没有网络连接？',
    '{ki}: Zu viele Anfragen – gleich noch einmal versuchen.':
        '{ki}：请求过多，请稍后再试。',
    'Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen.':
        '没有 API 密钥，请在“设置 → 连接 → {ki}”中输入。',
    'Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein Bild, kein Dateiname. Braucht einen eigenen API-Key.':
        '在大片段编辑器的“更多”›“AI 和模板”中：你写下希望对剪辑做什么，{ki} 建议步骤，你可以应用或丢弃。只发送你的要求和以数字表示的剪辑，不发送图片和文件名。需要你自己的 API 密钥。',
    '{ki}':
        '{ki}',
    'Im Clip-Editor {ki} nutzen':
        '在片段编辑器中使用 {ki}',
    'z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short':
        '例如：去掉前 10 秒，从 0:40 起两倍速，做成短视频',
    'Vorschlagen':
        '建议',
    'Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst.':
        '将你的要求和以数字表示的剪辑（时间、速度、淡入淡出，不含图片和文件名）发送给 {ki}；在你应用之前不会有任何更改。',
    'Übernehmen':
        '应用',
    'Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z).':
        '执行建议的步骤，可一步撤销（Ctrl+Z）。',
    'Verwerfen':
        '丢弃',
    'Vergisst den Vorschlag; der Schnitt bleibt, wie er ist.':
        '放弃该建议；剪辑保持不变。',
    'Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} nutzen“ einschalten und einen API-Key eintragen.':
        '已关闭：请在“设置 → 连接 → {ki}”中开启“在片段编辑器中使用 {ki}”并输入 API 密钥。',
    'Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen.':
        '剪辑在此期间已更改，请重新获取建议。',
    '{ki} hat keinen passenden Schritt gefunden.':
        '{ki} 没有找到合适的步骤。',
    'Übernommen – Strg+Z macht es rückgängig.':
        '已应用，按 Ctrl+Z 撤销。',
    'übersprungen: {why}':
        '已跳过：{why}',
    'unbekannte Aktion':
        '未知操作',
    'Zeiten fehlen':
        '缺少时间',
    'Bereich zu kurz oder ausserhalb':
        '范围太短或超出范围',
    'Tempo nicht erlaubt':
        '不支持该速度',
    '{a}–{b} mit Tempo {f}×':
        '{a}–{b} 以 {f}× 速度',
    'würde alles entfernen':
        '会删除所有内容',
    '{a}–{b} herausgeschnitten':
        '已剪掉 {a}–{b}',
    'nur {a}–{b} behalten':
        '只保留 {a}–{b}',
    'Stelle ausserhalb':
        '时刻超出范围',
    'Schnitt bei {a}':
        '在 {a} 处分割',
    'keine Änderung':
        '无更改',
    'Blende ungültig':
        '不支持该淡变',
    'Standbild: Dauer ungültig':
        '定格画面：不允许该时长',
    'Untertitel zu kurz':
        '字幕太短',
    '{n} weitere Schritte nicht ausgeführt (höchstens {max})':
        '另有 {n} 个步骤未执行（最多 {max} 个）',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen.':
        '现在无法执行，请先完成当前编辑，然后再应用。',
    'Standbild bei {a} für {s} s':
        '在 {a} 处定格 {s} 秒',
    'Blende ohne Dauer':
        '淡变没有时长',
    'Blenden: ein {i} s, aus {o} s':
        '淡变：淡入 {i} 秒，淡出 {o} 秒',
    'Export-Art unbekannt':
        '未知导出类型',
    'Export-Art: {m}':
        '导出类型：{m}',
    'nur bei Export-Art Short':
        '仅适用于导出类型“短视频”',
    'Text fehlt':
        '缺少文字',
    'Short-Titel „{t}“':
        '短视频标题“{t}”',
    'Untertitel: Zeiten fehlen':
        '字幕：缺少时间',
    'zu viele Untertitel':
        '字幕过多',
    'Untertitel {a}–{b}: „{t}“':
        '字幕 {a}–{b}：“{t}”',
    '{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der {ki_site} erlauben („API-Key holen“ öffnet sie).':
        '{ki}：此 API 密钥缺少读取模型列表的权限（“api.model.read”），请在 {ki_site} 中允许（“获取 API 密钥”会打开它）。',
    '{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen („API-Key holen“ öffnet sie).':
        '{ki}：此 API 密钥无权发送请求，请在 {ki_site} 中检查（“获取 API 密钥”会打开它）。',
    '{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen („API-Key holen“ öffnet die {ki_site}).':
        '{ki}：API 密钥未被接受，请在“设置 → 连接”中检查（“获取 API 密钥”会打开 {ki_site}）。',
    '{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → „Guthaben aufladen“.':
        '{ki}：API 账户余额不足，请前往“设置 → 连接 → 充值”。',
    'API-Key holen':
        '获取 API 密钥',
    'Guthaben aufladen':
        '充值',
    'Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen Key anlegen und hier einfügen.':
        '在浏览器中打开 {ki_site} 的“API keys”页面（{ki_site_host}）。在那里创建密钥并粘贴到这里。',
    'Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem {ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.':
        '在浏览器中打开 {ki_site} 的“Billing”页面。API 需预先付费，与 {ki} 订阅分开；在那里也可以设置每月支出上限。',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. Braucht einen eigenen API-Key.':
        '在搜索（Ctrl+F）中显示“问 {ki}”行。只有当你选择它时，你的问题以及设置、页面和操作的名称才会发送给 {ki}（{ki_host}），绝不发送对局、地图或游戏数据。需要你自己的 API 密钥。',
    'Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet einen kleinen Betrag deines API-Guthabens).':
        '向 {ki} 发送一个小的测试问题，并告诉你 API 密钥是否被接受（会消耗少量 API 余额）。',
    'Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.':
        '从这台电脑上移除 API 密钥；之后搜索不再询问 {ki}。',
    'In der Suche {ki} fragen können':
        '让搜索询问 {ki}',
    'API-Key':
        'API 密钥',
    'Key prüfen':
        '检查密钥',
    'Key löschen':
        '删除密钥',
    '{ki}: Key funktioniert.':
        '{ki}：密钥有效。',
    '{ki}: prüfe den Key …':
        '{ki}：正在检查密钥…',
    '{ki}: kein API-Key eingetragen.':
        '{ki}：未输入 API 密钥。',
    '{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).':
        '{ki}：这看起来不像 API 密钥（它以 {ki_prefix} 开头）。',
    '{ki}: Key eingetragen.':
        '{ki}：已输入密钥。',
    'Einrichtung':
        '设置',
    'Optional':
        '可选',
    '{n} von {total} angesehen':
        '已查看 {n}/{total}',
    'Killer – am häufigsten':
        '杀手 – 最常见',
    'Runden dieser Auswahl':
        '此筛选的对局',
    'Alle Runden der Auswahl':
        '此筛选的全部对局',
    'Weitere Auswertungen':
        '更多分析',
    'Region: {name}':
        '区域：{name}',
    'Killer: {name}':
        '杀手：{name}',
    'Map: {name}':
        '地图：{name}',
    'Modus: {name}':
        '模式：{name}',
    'Ohne Farming':
        '不含刷分',
    'Diesen Filter entfernen – die Statistik zeigt dann wieder alle.':
        '移除此筛选 – 统计将再次显示全部。',
    'Zurück zur Übersicht der Statistik.':
        '返回统计概览。',
    'Öffnet „{name}“ mit allen Zahlen dazu.':
        '打开“{name}”及其全部数据。',
    'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.':
        '打开此筛选的完整对局列表 – 可在那里更正、删除和导出对局。',
    'Favoriten':
        '收藏',
    'Favorit':
        '收藏',
    'Favorit an/aus':
        '收藏 开/关',
    'Realm …':
        '领域 …',
    'Nur die Maps eines Realms zeigen.':
        '只显示一个领域的地图。',
    'Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese.':
        '将地图设为收藏——上方的“收藏”只显示这些地图。',
    'Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder Rechtsklick auf eine Kachel.':
        '还没有收藏。点击一张地图并在右侧按“收藏”——或右键点击图块。',
    'Nur Fehler':
        '仅错误',
    'Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.':
        '显示所有行。数字表示日志中的行数。',
    'Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen dieser Art das Log hält.':
        '只显示此类——再点一次可加入或移除。数字表示日志中此类的行数。',
    'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.':
        '只显示错误——快速查看哪里出了问题。',
    'schnellste':
        '最快',
    'Schritt {n} von {total}':
        '第 {n} 步，共 {total} 步',
    'Sprache':
        '语言',
    'Sprache dieses Programms:':
        '本程序的语言：',
    'Weiter':
        '下一步',
    'Zurück':
        '上一步',
    'Überspringen':
        '跳过',
    'Einrichtung: {step}':
        '设置：{step}',
    'Aufgeteilt':
        '细分',
    'CPU-Temperatur':
        'CPU 温度',
    'GPU gedrosselt':
        'GPU 降频',
    'GPU-Leistung':
        'GPU 功耗',
    'GPU-Speicher':
        'GPU 显存',
    'GPU-Temperatur':
        'GPU 温度',
    'Hotspot':
        '热点',
    'Höchstwert':
        '最高',
    'Höchstwerte':
        '最高值',
    'RAM':
        'RAM',
    'Runden, zusammen {time}':
        '局，共 {time}',
    'VRAM':
        'VRAM',
    'Wert':
        '数值',
    '{n} von {total}':
        '{n}/{total}',
    'Ø CPU-Temperatur':
        '平均 CPU 温度',
    'Ø GPU-Last':
        '平均 GPU 负载',
    'Ø GPU-Leistung':
        '平均 GPU 功耗',
    'Ø GPU-Temperatur':
        '平均 GPU 温度',
    'über {n} Runden':
        '共 {n} 局',
    'Bilanz: Ø 2,8 Kills · 12 Runden':
        '战绩：平均 2.8 击杀 · 12 局',
    'Infos und Schrift (Name, Timer, Bilanz, Server)':
        '信息和文字（名称、计时器、战绩、服务器）',
    'Eigenes Element unter der Karte':
        '独立元素，位于地图下方',
    'Eigenes Element über der Karte':
        '独立元素，位于地图上方',
    'Eigenes Element, eigene Position':
        '独立元素，自定义位置',
    'Mit der Karte verbunden, unten':
        '与地图相连，位于下方',
    'Mit der Karte verbunden, oben':
        '与地图相连，位于上方',
    'Infos':
        '信息',
    'INFOS':
        '信息',
    'In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine Sofort-Clips (F8) und keinen Vorlauf.':
        'OBS 的回放缓存未启用：在 OBS 中依次打开“设置 → 输出 → 回放缓存 → 启用回放缓存”并应用。没有它就没有即时片段（F8）和预录。',
    'Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)':
        'OBS 中未启用回放缓存（设置 → 输出 → 回放缓存）',
    'Karten im selben Balken gleich breit':
        '同一黑边中的卡片宽度相同',
    'Zu einer Spalte zusammenführen':
        '合并为一列',
    'Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – untereinander ergeben sie eine Spalte mit bündigen Rändern.':
        '位于同一黑边中的卡片按其中最宽的一张绘制，上下排列时形成边缘对齐的一列。',
    'Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der Systemwerte. Rückgängig mit Strg+Z.':
        '“今日”放在系统数值下方，音乐放在“今日”下方，宽度一致，在系统数值所在的黑边中排成一列。按 Ctrl+Z 撤销。',
    'Cover':
        '封面',
    'Wie der Stil':
        '跟随样式',
    'Rund':
        '圆角',
    'Eckig':
        '直角',
    '{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr (der schwarze Balken ist voll).':
        '{what} 在这里已达最大，滑块超过 {cap} % 后不再有变化（黑边已填满）。',
    'Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).':
        '开启“地图可以比黑边更大”可以更大（此时它会延伸到游戏画面中）。',
    'Spielbild':
        '游戏画面',
    'Map-Name':
        '地图名称',
    'Gold (Standard)':
        '金色（默认）',
    'Blutrot':
        '血红',
    'Eisblau':
        '冰蓝',
    'Giftgrün':
        '毒绿',
    'Lila':
        '紫色',
    '„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit':
        '“今日”：对局数、游戏时长、平均击杀/逃脱、时钟',
    'Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den Grössenregler („Heute“ wählen).':
        '对局中地图显示在屏幕上时的独立卡片：今天玩了多少局、玩了多久、来自统计页面的平均击杀或逃脱，以及当前时间。位置在下方设置，大小通过大小滑块设置（选择“今日”）。',
    'Dunkle Fläche hinter „Heute“':
        '“今日”后面的深色背景',
    'Vorlage':
        '预设',
    # 1.57.42: own presets
    'Eigene Vorlagen':
        '自定义预设',
    'Eigene: {name}':
        '自定义：{name}',
    'Gib zuerst einen Namen für die Vorlage ein.':
        '请先输入预设名称。',
    'Speichert Position und Grösse aller Elemente unter diesem Namen – danach oben unter „Vorlage“ wählbar.':
        '以此名称保存所有元素的位置和大小——之后可在上方“预设”中选择。',
    'Wähle oben unter „Vorlage“ eine eigene Vorlage aus.':
        '请在上方“预设”中选择一个自定义预设。',
    'Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).':
        '删除上方“预设”中选中的自定义预设（或与输入名称相同的预设）。',
    'Eigene Vorlage löschen':
        '删除自定义预设',
    'Vorlage anwenden':
        '应用预设',
    'Alles links':
        '全部在左',
    'Alles rechts':
        '全部在右',
    'Verteilt: Karte links, Werte rechts':
        '分散：地图在左，数值在右',
    'Vorlage „{name}“ angewendet.':
        '已应用预设“{name}”。',
    'Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt die vorherige zurück.':
        '一次性将地图、系统数值、“今日”和音乐放到所选的排列中。“撤销”可恢复之前的排列。',
    'Weich ein- und ausblenden':
        '平滑淡入淡出',
    'In kleinen DBD-Fenstern ausblenden':
        'DBD 窗口较小时隐藏',
    'Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und aufgenommen.':
        'DBD 窗口较小（{w}×{h}），悬浮窗已隐藏，对局仍会被计入和录制。',
    'Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '更新已锁定：有对局正在进行。对局结束后请再次点击“更新并重启”。',
    'Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby war schon voll.':
        '所选范围内的全部刷分对局，即使开启了“隐藏刷分”。识别有误？在“最近对局”中修改。等待时间为立即：大厅当时已满。',
    'Keine Farming-Runden in dieser Auswahl.':
        '此筛选范围内没有刷分对局。',
    '{n} als Killer · {m} als Survivor':
        '{n} 局杀手 · {m} 局幸存者',
    'Spielzeit':
        '游戏时长',
    'vom Map-Banner bis zum Rundenende':
        '从地图横幅到对局结束',
    'BP':
        '血点',
    '{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.':
        '{n} 场已保存的比赛有配装，但都不在此筛选范围内。自定义对局只在角色筛选为“自定义对局”时计入，刷分对局在“隐藏刷分”时不计入，不足一分钟、早于第一场 Fog Scout 对局或已删除的比赛完全不计入。',
    'DBD-Fenster wieder gross genug – Overlay wieder an.':
        'DBD 窗口重新足够大，悬浮窗已恢复。',
    'Overlay anzeigen':
        '显示悬浮窗',
    'Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.':
        '总开关：关闭 = 程序在游戏中不显示任何内容（地图、系统数值、今日、音乐）。识别、统计和录像继续进行。概览页上也有一个按钮。',
    'Overlay eingeschaltet.':
        '悬浮窗已开启。',
    'Overlay ausgeschaltet – die Erkennung läuft weiter.':
        '悬浮窗已关闭，识别继续进行。',
    'Overlay ausschalten':
        '关闭悬浮窗',
    'Overlay einschalten':
        '开启悬浮窗',
    'Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die Erkennung, Statistik und Aufnahmen laufen weiter.':
        '隐藏程序在游戏中显示的所有内容：地图、系统数值、今日、音乐。识别、统计和录像继续进行。',
    'Zeigt das Overlay im Spiel wieder an.':
        '在游戏中重新显示悬浮窗。',
    'Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. Die Musik hat ihr eigenes Häkchen.':
        '地图、系统数值和“今日”在三分之一秒内淡入淡出，而不是突然弹出。音乐有单独的复选框。',
    'Unter „Heute“':
        '“今日”下方',
    'Unter der Musik':
        '音乐下方',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.':
        '在“今日”后面加一块带圆角的半透明深色背景。',
    'HEUTE':
        '今日',
    'ENTKOMMEN ':
        '逃脱 ',
    'HEUTE ':
        '今日 ',
    'UHR ':
        '时间 ',
    '{n} RUNDEN · {time}':
        '{n} 局 · {time}',
    'Ø KILLS ':
        '平均击杀 ',
    'NORMAL ':
        '普通 ',
    'FARMING ':
        '刷分 ',
    'BP/H ':
        '血点/时 ',
    'OLED-Schwarz':
        'OLED 黑',
    'Hintergründe fast schwarz statt dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder Akzentfarbe. Im hellen Modus ohne Wirkung.':
        '背景使用近黑色而非深灰，适合 OLED 屏幕，且与所有强调色搭配。浅色模式下无效。',
    'Eigene Farbe':
        '自定义颜色',
    'Eigene Farbe …':
        '自定义颜色…',
    'Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar ist.':
        '选择任意颜色，程序会调整其亮度，直到所有内容都清晰可读。',
    '„Läuft gerade“: Titel, Interpret und Cover':
        '“正在播放”：标题、艺术家和封面',
    'Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.':
        '从 Windows 媒体控件（与 Windows 音量浮窗中的列表相同）读取标题和艺术家，仅用于显示，程序不控制也不保存任何内容。',
    'Unter den Systemwerten':
        '系统数值下方',
    'Rechts unten im Balken':
        '黑边内右下',
    'Links unten im Balken':
        '黑边内左下',
    'MUSIK':
        '音乐',
    'läuft gerade':
        '正在播放',
    'Albumcover zeigen':
        '显示专辑封面',
    'Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik':
        '也显示视频（YouTube、Twitch…），关闭：仅音乐',
    'Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, ein Video nicht.':
        '媒体控件也会报告浏览器中的视频。开启：视频显示为“▶ 标题”，下方是频道。关闭：卡片只显示音乐。通过专辑区分：音乐服务会报告专辑，视频则不会。',
    'Balken in der Farbe des Covers':
        '进度条使用封面颜色',
    'Dunkle Fläche hinter Karte und Infos':
        '地图及其文字行后面的深色背景',
    'Dunkle Fläche hinter den Systemwerten':
        '系统数值后面的深色背景',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter „Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.':
        '在地图、计时器和信息行后面（“正在等待地图”后面也有）加一块带圆角的半透明深色背景，在游戏的明亮部分上也易于阅读。',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.':
        '在系统数值和“今日”后面加一块带圆角的半透明深色背景。',
    'Restzeit statt Länge (−1:46)':
        '显示剩余时间而非总时长（−1:46）',
    'Dunkle Fläche hinter der Musikkarte':
        '音乐卡片后面的深色背景',
    'Weich ein- und ausblenden (auch beim nächsten Lied)':
        '平滑淡入淡出（切换下一首时也是）',
    'Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.':
        '进度条采用专辑封面的主色，就像 Spotify 一样。灰色封面：白色。',
    'Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.':
        '进度条右侧显示歌曲还剩多长时间，而不是总时长。',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die Karte über hellen Stellen im Spiel liegt.':
        '在封面和文字后面加一块带圆角的半透明深色背景，卡片位于游戏的明亮部分上时也易于阅读。',
    'Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein neues Lied beginnt.':
        '音乐卡片在三分之一秒内淡入淡出，而不是突然弹出，开始播放新歌时也是如此。',
    'Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.':
        '在标题和艺术家左侧显示歌曲图片，由 Windows 提供；只保存在内存中。',
    'Gross – Cover oben, Titel darunter':
        '大 – 封面在上，标题在下',
    'Kompakt – Cover links':
        '紧凑 – 封面在左',
    'Fortschritt des Lieds zeigen':
        '显示歌曲进度',
    'Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.':
        '在标题和艺术家下方显示歌曲播放到哪里，带进度条和时长，就像 Spotify 一样。',
    'KARTE · Strg+Mausrad = Grösse':
        '地图 · Ctrl+滚轮 = 大小',
    'Ziehst: {name}':
        '正在拖动：{name}',
    'Unter der Maus: {name}':
        '鼠标下方：{name}',
    'Kartenstil':
        '地图样式',
    'Kartenstil: {style}.':
        '地图样式：{style}。',
    'Map wählen …':
        '选择地图…',
    'Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten Match übernimmt die automatische Erkennung wieder.':
        '前往“地图”页面：手动显示一张地图（双击或“显示”）。下一场对局时自动识别会重新接管。',
    'Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über „Map wählen“.':
        '对局中地图横幅一出现就会自动显示，也可通过“选择地图”手动显示。',
    'Wann zeigen':
        '显示时机',
    'Alle Maps':
        '所有地图',
    'Zuletzt gespielt':
        '最近玩过',
    'Suchen: Name, Realm, Abkürzung …':
        '搜索：名称、领域、缩写…',
    'Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die Erkennung übernimmt beim nächsten Match wieder.':
        '单击或 Enter = 大图查看 · 双击或 Ctrl+Enter = 立即显示。下一场对局时识别功能会重新接管。',
    'Zurück zu den Karten des Realms (Esc).':
        '返回该领域的地图（Esc）。',
    'Allgemein':
        '常规',
    'Alle Einstellungen zurücksetzen':
        '重置所有设置',
    'Alle Einstellungen zurückgesetzt.':
        '所有设置已重置。',
    'Standard wiederherstellen':
        '恢复默认',
    'Ausschalten':
        '关闭',
    '{free} von {total} Regionen freigegeben':
        '{total} 个区域中允许 {free} 个',
    'DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.':
        'DBD 正在运行，更改在 DBD 重新启动后才会生效。',
    'Suchen …':
        '搜索…',
    'Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, Server-Auswahl im Programm …). Runden, Match-Daten und eigene Bilder bleiben; das Programm startet danach neu. Vorher sichern: „Einstellungen exportieren“.':
        '将所有设置重置为初始状态（悬浮窗、快捷键、识别、程序中的区域选择…）。对局、比赛数据和自己的图片会保留；之后程序将重新启动。请先备份：“导出设置”。',
    'Grösse {pct} %':
        '大小 {pct} %',
    'Eigene Einstellungen dieser Map: {what}':
        '此地图的自定义设置：{what}',
    'Eigene Grösse und Drehung zurücksetzen':
        '重置自定义大小和旋转',
    'Kartenbild ersetzen …':
        '替换地图图片…',
    'Im schwarzen Rand, solange die Karte im Match zu sehen ist. Das meiste kommt von Windows und vom NVIDIA-Treiber. CPU-Temperatur, CPU-Leistung, Hotspot und FPS misst nur HWiNFO („Shared Memory Support“ an). Fehlt ein Wert, fehlt auch sein Feld. FPS zeigen auch Steam und die Xbox Game Bar, ohne HWiNFO.':
        '对局中地图显示在屏幕上时位于黑边中。大部分数值来自 Windows 和 NVIDIA 驱动程序。CPU 温度、CPU 功耗、热点温度和 FPS 只能由 HWiNFO 测量（需开启“Shared Memory Support”）。缺少的数值不会显示对应栏位。没有 HWiNFO 时，也可以用 Steam 和 Xbox Game Bar 查看 FPS。',
    'Stärkster CPU-Kern (Last)':
        '最忙的 CPU 核心（负载）',
    'CPU-Leistung in Watt (HWiNFO)':
        'CPU 功耗（瓦，HWiNFO）',
    'In jeder Darstellung':
        '所有显示方式',
    'KERN MAX':
        '最忙核心',
    '{n} % Leistung':
        '功耗 {n} %',
    'Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.':
        '负载最高的处理器核心。DBD 只使用少数核心，即使 CPU 负载看起来很低，也可能有一个核心已满载。数据来自 HWiNFO，没有时来自 Windows。适用于所有显示方式。默认关闭。',
    'Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.':
        '处理器当前的功耗，仅在使用 HWiNFO 时提供。适用于所有显示方式。默认关闭。',
    'Standard (wie ausgeliefert)':
        '标准（初始状态）',
    'Fenster {size}':
        '窗口 {size}',
    'alle Fenstergrössen':
        '所有窗口大小',
    'Gilt für: {window}':
        '适用于：{window}',
    'Gilt für: {maps} · {window}':
        '适用于：{maps} · {window}',
    'nur {map}':
        '仅 {map}',
    'alle Maps (keine Map eingeblendet)':
        '所有地图（屏幕上无地图）',
    'Letzte 7 Tage':
        '最近 7 天',
    'Letzte 30 Tage':
        '最近 30 天',
    'Rolle/Killer':
        '角色/杀手',
    'Weitere 100 Runden anzeigen':
        '再显示 100 局',
    'Runden exportieren':
        '导出对局',
    '{n} Runden exportiert: {path}':
        '已导出 {n} 局：{path}',
    'Median':
        '中位数',
    '{n} Runden':
        '{n} 局',
    'Längste':
        '最长',
    'Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 ältere an.':
        '列表显示所选范围内最新的 100 局；每次点击会追加 100 局更早的对局。',
    'Server-Tab öffnen':
        '打开服务器选项卡',
    'Match-Daten einrichten …':
        '设置比赛数据…',
    'Einrichten …':
        '设置…',
    'Noch keine Runden heute':
        '今天还没有对局',
    'Stats-Seite':
        '统计页面',
    'nicht eingerichtet':
        '未设置',
    'Match-Daten':
        '比赛数据',
    'Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, danach zählen Kills, Entkommen und Bloodpoints in der Statistik.':
        '前往“设置 → 比赛数据 → 官方比赛数据”：将用户脚本装入浏览器一次，之后击杀、逃脱和血点就会计入统计。',
    'CPU DROSSELT (TEMP.)':
        'CPU 降频（温度）',
    'CPU gedr.':
        'CPU 降频',
    'GPU gedr.':
        'GPU 降频',
    'CPU gedrosselt':
        'CPU 降频',
    'CPU Ø W':
        'CPU 平均瓦数',
    'CPU-Leistung':
        'CPU 功耗',
    'Kern Ø %':
        '核心平均 %',
    'Ø CPU-Leistung':
        '平均 CPU 功耗',
    'Ø stärkster CPU-Kern':
        '最忙 CPU 核心平均',
    'Niedrigstes FPS-Tief':
        '最低 FPS low',
    'Ø FPS':
        '平均 FPS',
    'Ø FPS-Tief':
        '平均 FPS low',
    'FPS Ø':
        'FPS 平均',
    'FPS Tief':
        'FPS low',
    'Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden':
        '单击：排序 · 右键单击：显示/隐藏列',
    'Alle Spalten zeigen':
        '显示所有列',
    'Exportieren …':
        '导出…',
    'Zeitraum':
        '时间范围',
    'Von':
        '从',
    'Bis':
        '到',
    'TT.MM.JJJJ HH:MM – auch nur ein Datum (ganzer Tag) oder nur eine Uhrzeit (heute); leer = offen.':
        'DD.MM.YYYY HH:MM，也可以只写日期（全天）或只写时间（今天）；留空 = 不限。',
    'Gestern':
        '昨天',
    'Alles':
        '全部',
    'Eigener Zeitraum':
        '自定义范围',
    'Filter':
        '筛选',
    'Custom Games einschliessen':
        '包括自定义对局',
    'Farming-Runden einschliessen':
        '包括刷分对局',
    'Spalten':
        '列',
    'Start':
        '开始',
    'Realm':
        '领域',
    'Ping (ms)':
        '延迟（毫秒）',
    'Kills':
        '击杀',
    'Normal':
        '普通',
    'ja':
        '是',
    'nein':
        '否',
    'CSV-Datei (Excel)':
        'CSV 文件（Excel）',
    'Textliste (eine Zeile je Runde)':
        '文本列表（每局一行）',
    '{n} Runden, {m} Spalten':
        '{n} 局，{m} 列',
    'Zeitangabe nicht lesbar: „{text}“ – Format TT.MM.JJJJ HH:MM.':
        '无法读取时间“{text}”，格式为 DD.MM.YYYY HH:MM。',
    'Nichts zu kopieren – keine Runde passt, oder keine Spalte gewählt.':
        '没有可复制的内容：没有匹配的对局，或未选择任何列。',
    'Nichts zu speichern – keine Runde passt, oder keine Spalte gewählt.':
        '没有可保存的内容：没有匹配的对局，或未选择任何列。',
    'In Zwischenablage kopieren':
        '复制到剪贴板',
    'Als Datei speichern …':
        '另存为文件…',
    'Schliessen':
        '关闭',
    '{n} Runden in die Zwischenablage kopiert.':
        '已将 {n} 局复制到剪贴板。',
    'Spalte „{name}“ mit ausgeben.':
        '包括“{name}”列。',
    'Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl – als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind vorbelegt.':
        '打开导出窗口：时间范围（也可指定起止）、角色、杀手、地图、区域、自选列，导出为 Excel 用的 CSV 或复制到剪贴板的文本列表。统计中的筛选条件会预先填入。',
    'Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – zum Einfügen in Discord, Excel oder einen Editor.':
        '以所选格式（CSV 或文本列表）将对局复制到剪贴板，可粘贴到 Discord、Excel 或编辑器中。',
    'Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) oder Textliste (.txt).':
        '将对局保存为文件：CSV（分号分隔，带 BOM 的 UTF-8，Excel 可直接打开）或文本列表（.txt）。',
    'Schliesst das Fenster.':
        '关闭窗口。',
    'Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.':
        '关闭：不包括自定义对局（自己的大厅、机器人）。',
    'Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.':
        '关闭：不包括刷分对局（跨平台关闭或刷分区域）。',
    'Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.':
        '每局一行，各列用分号分隔，带标题行。',
    'Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – zum Einfügen in einen Chat.':
        '每局一行，所选列用“ · ”分隔，不带标题，可直接粘贴到聊天中。',
    'Verbindungen':
        '连接',
    'Ton':
        '声音',
    'Aufräumen':
        '清理',
    'Port':
        '端口',
    'Passwort':
        '密码',
    'Verbindung testen':
        '测试连接',
    'Aufnahmeordner wählen …':
        '选择录像文件夹…',
    '(kein Ordner gewählt)':
        '（未选择文件夹）',
    'Platz für Aufnahmen':
        '录像空间',
    'Ganze Platte (Älteste weg, wenn sie voll wird)':
        '整个驱动器（满时删除最旧的）',
    'Vorlauf aus dem OBS-Wiederholungspuffer sichern':
        '保留 OBS 回放缓存中的前导部分',
    'Ordner für die Aufnahmen (z. B. auf der externen Platte)':
        '录像文件夹（例如在外部驱动器上）',
    'Aufnahmeordner: {path}':
        '录像文件夹：{path}',
    'Verbinde mit OBS …':
        '正在连接 OBS…',
    'Aufnahme: {text}':
        '录像：{text}',
    'Aufnahme gespeichert: {file}':
        '录像已保存：{file}',
    'Aufnahmen gelöscht (Platz): {n}':
        '已删除录像（空间）：{n}',
    'OBS hat die Verbindung geschlossen':
        'OBS 关闭了连接',
    'OBS antwortet nicht auf die Anfrage {kind}':
        'OBS 未响应请求 {kind}',
    'OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})':
        '无法连接 OBS：OBS 是否正在运行且已开启 WebSocket 服务器？（{error}）',
    'Keine Antwort von obs-websocket':
        'obs-websocket 没有响应',
    'Kein obs-websocket auf diesem Port':
        '此端口上没有 obs-websocket',
    'Falsche WebSocket-Antwort':
        'WebSocket 响应错误',
    'Unerwartete Begrüssung von OBS':
        'OBS 的问候消息异常',
    'Unerwartete Antwort von OBS':
        'OBS 的响应异常',
    'OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)':
        'OBS 需要密码（OBS：工具 → WebSocket 服务器设置）',
    'OBS hat die Anmeldung abgelehnt – Passwort falsch?':
        'OBS 拒绝了登录，密码错误？',
    'OBS {version} verbunden':
        '已连接 OBS {version}',
    'nimmt gerade auf':
        '正在录制',
    'bereit':
        '就绪',
    'Wiederholungspuffer läuft':
        '回放缓存运行中',
    'Wiederholungspuffer aus (kein Vorlauf)':
        '回放缓存已关闭（无预录）',
    'Ordner: {folder}':
        '文件夹：{folder}',
    'Ordner/Laufwerk nicht gefunden':
        '未找到文件夹/驱动器',
    'Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen':
        '录像驱动器几乎已满，该局不会被录制',
    'OBS nimmt schon auf (von Hand?) – nichts gestartet':
        'OBS 已在录制（手动？），未开始任何录制',
    'Nimmt die Runde auf':
        '正在录制对局',
    "Aufnahme liegt in OBS' eigenem Ordner: {path}":
        '录像位于 OBS 自己的文件夹中：{path}',
    'Gespeichert: {file}':
        '已保存：{file}',
    'Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.':
        '程序在地图横幅时开始 OBS 录制，在检测到对局结束时停止（obs-websocket，仅在这台电脑上）。OBS 必须在运行。',
    'Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer und ob der Aufnahmeordner erreichbar ist.':
        '连接一次 OBS，显示其版本、是否在录制、回放缓存以及录像文件夹是否可访问。',
    'Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.':
        '如果 OBS 的回放缓存正在运行，会在地图横幅时保存它，这样开头（出生点）就不会缺失，但文件中也会包含大厅和加载界面。自 1.5.5 起默认关闭（用户希望：只录对局）。该文件以“(Vorlauf)”放在对局录像旁边。',
    'Wiederholungspuffer mit DBD starten und stoppen':
        '随 DBD 启动和停止回放缓存',
    'Nur das DBD-Fenster aufnehmen':
        '只录制 DBD 窗口',
    'Bildquelle {name} über {over} gelegt':
        '图像源 {name} 已放在 {over} 之上',
    'Bildquelle angelegt: {name} (Szene „{scene}“)':
        '已创建图像源：{name}（场景“{scene}”）',
    'Bildquelle in der Szene „{scene}“ ausgeblendet: {name}':
        '已在场景“{scene}”中隐藏图像源：{name}',
    'Bildquelle zur Szene „{scene}“ hinzugefügt: {name}':
        '已将图像源添加到场景“{scene}”：{name}',
    'Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        '已在场景“{scene}”中重新显示图像源：{name}',
    'Bildquelle {name} zeigt jetzt {exe}':
        '图像源 {name} 现在显示 {exe}',
    'DBD-Fenster in OBS nicht eingerichtet: {error}':
        '未在 OBS 中设置 DBD 窗口：{error}',
    'OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin keine Sofort-Clips (F8) und kein Vorlauf.':
        'OBS 无法启动回放缓存（OBS 报告输出错误，多半是编码器问题，详见 OBS 日志）。程序只会在下次启动 DBD 时重试；在此之前没有即时片段（F8）和预录。',
    "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows auf. Aus: die Quelle wird nur ausgeblendet, deine eigene Bildschirmaufnahme bleibt unangetastet.":
        "程序会在 OBS 中创建窗口采集源“Fog Scout – DBD-Fenster”（位于当前播出场景的最上层，适配画布），并将其切换到 Steam、Epic 或 Store 版本。这样只录制游戏，不含 Discord、通知以及本程序的悬浮窗。此处 OBS 通过 Windows 采集。关闭：该源只会被隐藏，你自己的显示器采集保持不变。",
    'Das Programm startet den Wiederholungspuffer in OBS, sobald DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er ausserhalb des Spiels nichts und du musst nicht daran denken.':
        'DBD 一运行，程序就启动 OBS 的回放缓存，DBD 关闭时将其停止，这样在游戏之外不消耗资源，你也无需操心。',
    'Nachlauf nach dem Rundenende':
        '对局结束后的尾段',
    'Overlay mit in die Aufnahme':
        '将悬浮窗录入录像',
    'Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.':
        '窗口采集不包含本程序的悬浮窗（它们是独立窗口）。勾选后，程序会将可见的悬浮窗（地图、文字行、系统数值、今日、音乐）作为图片写入其缓存文件夹，并在 OBS 中基于它创建图像源“Fog Scout – Overlay”，位置正好与悬浮窗在 DBD 窗口上的位置相同。仅与“只录制 DBD 窗口”一起使用；显示器采集本来就会显示悬浮窗。关闭：该源只会被隐藏。',
    'Overlay in OBS nicht eingerichtet: {error}':
        '未在 OBS 中设置悬浮窗：{error}',
    '{n} s':
        '{n} 秒',
    'keiner':
        '无',
    'Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.':
        '录像驱动器未连接，对局不会被录制。',
    'OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})':
        'OBS 未运行，对局不会被录制。（{error}）',
    'OBS bereit – Runden werden aufgenommen':
        'OBS 已就绪，对局会被录制',
    'Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).':
        '录像似乎已损坏（{why}）：{file}，请检查 OBS 设置（编码器、驱动器）。',
    'Aufnahme':
        '录像',
    'Vorlauf und Runde zu einer Datei zusammenfügen':
        '将预录和对局合并为一个文件',
    'Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme – ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.':
        '对局结束后，ffmpeg 会把预录放在录像前面，不重新编码，几秒钟即可完成。自 1.5.5 起默认关闭：在用户的电脑上，合并文件中的对局部分播放过快。如果失败，两个文件都会保留。',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; bis dahin bleibt der Vorlauf eine eigene Datei.':
        '缺少 ffmpeg（imageio-ffmpeg 包），start.bat 会在下次启动时安装它；在此之前预录仍是一个单独的文件。',
    'Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben':
        '已保存：{file}，预录未合并，作为单独的文件放在旁边',
    'Clip-Marke setzen':
        '设置片段标记',
    'Clip-Marke {n} bei {pos} gesetzt.':
        '已在 {pos} 处设置片段标记 {n}。',
    'Keine Aufnahme läuft – keine Clip-Marke gesetzt.':
        '没有正在进行的录制，未设置片段标记。',
    'Aufnahmen':
        '录像',
    'Aufnahmen einrichten …':
        '设置录像…',
    'Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).':
        '打开录像的设置（文件夹、连接）。',
    'Platte nicht angeschlossen':
        '驱动器未连接',
    'kein Ordner gewählt':
        '未选择文件夹',
    'Platz wird gemessen …':
        '正在测量空间…',
    '{n} mit Marke':
        '{n} 个带标记',
    'älteste {date}':
        '最早 {date}',
    '{size} frei':
        '可用 {size}',
    '1 Aufnahme':
        '1 个录像',
    '{n} Aufnahmen':
        '{n} 个录像',
    'Abspielen':
        '播放',
    'Alle Aufnahmen':
        '所有录像',
    'Aufnahme fehlt: {file}':
        '录像缺失：{file}',
    'Aufnahme gelöscht: {file}':
        '录像已删除：{file}',
    'Aufnahme löschen':
        '删除录像',
    'Aufnahme nicht gelöscht ({error}): {file}':
        '录像未删除（{error}）：{file}',
    'Aufnahme wird behalten: {file}':
        '录像将被保留：{file}',
    'Aufnahme wird nicht mehr behalten: {file}':
        '录像不再保留：{file}',
    'Aufnahme-Laufwerk nicht angeschlossen.':
        '录像驱动器未连接。',
    'Aufnahmeordner öffnen':
        '打开录像文件夹',
    'Behalten':
        '保留',
    'Beschädigt':
        '已损坏',
    'Datei':
        '文件',
    'Einschalten unter Einstellungen → Aufnahmen.':
        '请在“设置 → 录像”中开启。',
    'Im Explorer zeigen':
        '在资源管理器中显示',
    'Keine Marken – F8 während der Runde setzt eine.':
        '没有标记，对局中按 F8 可设置标记。',
    'Marken: {list}':
        '标记：{list}',
    'Mit Marke':
        '带标记',
    'Nicht mehr behalten':
        '取消保留',
    'Noch kein Aufnahmeordner gewählt.':
        '尚未选择录像文件夹。',
    'fehlt':
        '缺失',
    '{file} von der Platte löschen?':
        '要从驱动器中删除 {file} 吗？',
    'Spielt die markierte Aufnahme im Standard-Videoplayer ab.':
        '用默认视频播放器播放标记的录像。',
    'Öffnet den Explorer mit der markierten Datei.':
        '打开资源管理器并选中标记的文件。',
    'Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal drücken hebt es auf.':
        '驱动器需要空间时，清理功能永远不会删除保留的录像。再按一次可撤销。',
    'Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.':
        '从驱动器中删除标记的录像（及其预录），会先确认。',
    'Öffnet den Aufnahmeordner im Explorer.':
        '在资源管理器中打开录像文件夹。',
    'Farming-Runden im Unterordner „Farming“ ablegen':
        '将刷分对局放入“Farming”子文件夹',
    'Runden, die das Programm als Farming erkennt (Crossplay aus oder die Farming-Region), landen im Unterordner „Farming“ des Aufnahmeordners statt zwischen den normalen Runden. Clips gehen immer in den Ordner „Clips“.':
        '程序识别为刷分的对局（跨平台关闭或刷分区域）会放入录像文件夹的“Farming”子文件夹，而不是与普通对局放在一起。片段始终放入“Clips”文件夹。',
    'Crossplay-Anzeige nicht lesbar – die Runde zählt nicht als Farming (Ausschnitt in debug/lobby).':
        '无法读取跨平台标识，该对局不计为刷分（截图在 debug/lobby 中）。',
    'Rolle für {n} Runden auf {role} geändert.':
        '{n} 局的角色已改为{role}。',
    '{n} Runden aus der Statistik löschen?':
        '要从统计中删除 {n} 局吗？',
    '{n} Runden gelöscht.':
        '已删除 {n} 局。',
    '{n} Runden zählen jetzt als Farming-Runden.':
        '{n} 局现在计为刷分对局。',
    '{n} Runden zählen wieder als normale Runden.':
        '{n} 局重新计为普通对局。',
    'Clip bearbeiten …':
        '编辑片段…',
    'Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.':
        '为标记的录像打开片段编辑器：预览、带标记的时间轴、设置开始/结束，将剪辑保存为 MP4 到“Clips”文件夹。',
    'Clip bearbeiten – {name}':
        '编辑片段 – {name}',
    "Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)": "快速（整段录像不重新编码，裁短的部分会精确剪切）",
    'Genau (Bild neu kodiert, dauert etwas)':
        '精确（重新编码画面，需要一点时间）',
    '5 Sekunden vor (Shift+→)':
        '前进 5 秒（Shift+→）',
    '5 Sekunden zurück (Shift+←)':
        '后退 5 秒（Shift+←）',
    '▶ Abspielen':
        '▶ 播放',
    '⏸ Pause':
        '⏸ 暂停',
    'Abspielen / Pause (Leertaste)':
        '播放/暂停（空格键）',
    'Start setzen':
        '设置开始',
    'Ende setzen':
        '设置结束',
    'Der Clip beginnt am Abspielkopf (Taste I).':
        '片段从播放头处开始（按键 I）。',
    'Der Clip endet am Abspielkopf (Taste O).':
        '片段在播放头处结束（按键 O）。',
    'Zur Marke ▸':
        '转到标记 ▸',
    'Marken (F8)':
        '标记（F8）',
    'Clip um Marke':
        '围绕标记的片段',
    'Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der nächsten am Abspielkopf) und endet {after} s danach.':
        '片段从所选标记前 {before} 秒开始（未选择时：离播放头最近的标记），在其后 {after} 秒结束。',
    'Springt zur nächsten F8-Marke (Taste M).':
        '跳到下一个 F8 标记（按键 M）。',
    'Clip: {start} – {end} ({length} s)':
        '片段：{start} – {end}（{length} 秒）',
    'Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows).':
        '预览时同时播放录像的声音（Windows）。',
    'Ton im Clip':
        '片段中的声音',
    'Abspielkopf hierher':
        '播放头移到此处',
    'Als Custom Game':
        '作为自定义对局',
    'Als Killer-Runde':
        '作为杀手对局',
    'Als Survivor-Runde':
        '作为幸存者对局',
    'Ausblenden':
        '隐藏',
    'Bild':
        '画面',
    'Clip beginnt hier':
        '片段从这里开始',
    'Clip endet hier':
        '片段在这里结束',
    'Dunkle Fläche dahinter':
        '后面加深色背景',
    'Grösse zurücksetzen':
        '重置大小',
    'Standbild gespeichert: {file}':
        '静帧已保存：{file}',
    'Standbild hier speichern':
        '在此处保存静帧',
    'Standbild nicht gespeichert.':
        '静帧未保存。',
    '{n} Runden löschen':
        '删除 {n} 局',
    'Grosser Editor …':
        '大编辑器…',
    'Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle und allen Tasten.':
        '在单独的窗口中打开片段，带打码、每个声源的音量和所有快捷键。',
    'Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton.':
        'Discord 语音聊天 – OBS 音轨 3。关闭 = 片段中没有 Discord 声音。',
    'Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird).':
        '你的麦克风 – OBS 音轨 4（仅当 OBS 录制它时）。',
    'Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen).':
        '此声源在片段中的音量（100 % = 与录制时相同）。',
    'Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).':
        '只有一条音轨。如需混音，OBS 需用音轨 1–4 录制（设置 → 录像）。',
    'ohne Ton':
        '无声音',
    'Ton neu gemischt':
        '声音已重新混音',
    'Clip speichern':
        '保存片段',
    'Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen.':
        '将剪辑保存为 MP4，放入录像旁边的“Clips”文件夹。',
    'Clips-Ordner öffnen':
        '打开片段文件夹',
    'Öffnet den Ordner „Clips“ im Explorer.':
        '在资源管理器中打开“Clips”文件夹。',
    'Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau.':
        '文件无法读取或缺少 ffmpeg，无法预览。',
    'Clips-Ordner nicht anlegbar: {error}':
        '无法创建片段文件夹：{error}',
    'Schreibe {file} …':
        '正在写入 {file}…',
    'Clip gespeichert: {file}':
        '片段已保存：{file}',
    'Clip nicht gespeichert: {why}':
        '片段未保存：{why}',
    '(Sofort-Clip)':
        '（即时片段）',
    'Aufnahme schon am Ladebildschirm starten':
        '在加载界面开始录制',
    'Aufnahme-Laufwerk nicht angeschlossen':
        '录像驱动器未连接',
    'Clip':
        '片段',
    'DBD':
        'DBD',
    'Discord':
        'Discord',
    'F8 speichert die letzten Sekunden als Sofort-Clip':
        'F8 将最后几秒保存为即时片段',
    'Kein Sofort-Clip: {why}':
        '没有即时片段：{why}',
    'Ladebildschirm vorbei – das Match beginnt.':
        '加载界面结束，对局开始。',
    'Mikrofon':
        '麦克风',
    'Spiel':
        '游戏',
    'Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner':
        '录制中：自加载界面起，正在等待地图横幅',
    'Nimmt die Runde auf (seit dem Ladebildschirm)':
        '正在录制对局（自加载界面起）',
    'OBS hat den Puffer nicht gespeichert':
        'OBS 未保存缓存',
    'Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}':
        '即时片段未能剪出，已保留整个缓冲区：{file}',
    'YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand.':
        'YouTube：整个缓冲区不会自动上传，只能手动上传。',
    'Clip nicht geschnitten':
        '片段未能剪出',
    'Der ganze Puffer ist behalten: {file}':
        '已保留整个缓冲区：{file}',
    'Sofort-Clip gespeichert ({n} s): {file}':
        '即时片段已保存（{n} 秒）：{file}',
    'Ton in OBS einstellen, sobald DBD startet:':
        'DBD 启动后立即在 OBS 中设置声音：',
    'Ton in OBS nicht eingestellt: {error}':
        '未在 OBS 中设置声音：{error}',
    'OBS bereit – Runden werden aufgenommen. {problem}':
        'OBS 已就绪，对局会被录制。{problem}',
    'Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)':
        '为了在片段编辑器中混音，在 OBS 中：设置 → 输出 → 输出模式“高级” → “录像”选项卡 → 勾选音轨 1 到 5（1 全部，2 游戏，3 Discord，4 麦克风，5 背景）',
    'Jede Tonquelle auf eine eigene OBS-Tonspur':
        '每个声源各占一条 OBS 音轨',
    'Sofort-Clip (F8) mit Ton von:':
        '即时片段（F8）的声音来自：',
    'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.':
        '与 Medal 类似：程序将 OBS 中的每个声源分配到音轨 1（全部，任何播放器都能播放）以及它自己的音轨：仅 DBD 为 2，Discord 为 3，麦克风为 4，OBS 中的其他声源（例如 Spotify、浏览器）为 5 = 背景。Windows 的桌面音频也包含 DBD 和 Discord，因此只在音轨 1 上。在片段编辑器中可以开关每个声源并设置其音量；保存时由 ffmpeg 混音。OBS 只有在输出模式“高级”且勾选了音轨 1 到 5 时才会写入这些音轨（MKV 或 MP4，不能是 FLV）；程序在 DBD 启动时检查并报告这一点，但不会更改 OBS 配置文件中的任何内容。关闭 = 音轨保持 OBS 中的设置。',
    'Nur der Ton von DBD im Sofort-Clip.':
        '即时片段中只有 DBD 的声音。',
    'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '录像或即时片段中包含 Discord（语音聊天）的声音。通话中的所有人都必须同意录制。',
    'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '你的麦克风 – OBS 中的“麦克风/辅助”源，或即时片段中的对应音轨。通话中的所有人都必须同意录制。',
    'Stimmen in der Aufnahme':
        '录像中的语音',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        '你的录像中也可能听到其他人的声音 – 来自 Discord、麦克风或桌面声音。请事先告诉他们，并且只在通话中所有人都同意时录制；在许多地方这是必须的。即时片段（F8）和上传到 YouTube 也是如此。',
    'Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        '再次去除 Discord：如果 OBS 将每个声源写入单独的音轨，可在片段编辑器中关闭 Discord 并重新保存 – 新文件就不含 Discord。录像和即时片段本身仍保留声音。哪些声音上传到 YouTube，可在 设置 → 连接 → YouTube 中设定。',
    'Ändern: Einstellungen → Aufnahmen.':
        '更改：设置 → 录像。',
    'Nur den hörbaren Ton hochladen':
        '仅上传可听到的声音',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.':
        '通话中的所有人都必须同意录制 – 最多上传一条音轨。如果为该片段选择了 Discord 和麦克风，它们会包含在内；对局则以即时片段的选择为准。',
    'für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)':
        '没有为声音选择声源（设置 → 录像 → “即时片段（F8）的声音来自”）',
    'bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch':
        '无法确定此片段的第一条音轨只包含所选声源。取消勾选“仅上传可听到的声音”后，会连同所有音轨一起上传',
    'die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        '此录像中所选的声源无法分开。取消勾选“仅上传可听到的声音”后，会连同所有音轨一起上传',
    'ffmpeg fehlt':
        '缺少 ffmpeg',
    'die Datei lässt sich nicht lesen':
        '无法读取该文件',
    'die Kopie mit nur einer Tonspur ist nicht gelungen':
        '未能生成只有一条音轨的副本',
    'der Ordner für die Kopie ist nicht benutzbar':
        '无法使用存放副本的文件夹',
    'zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur':
        '{drive} 空间不足，无法存放只有一条音轨的副本',
    'YouTube: bereitet den Upload vor (nur eine Tonspur)':
        'YouTube：正在准备上传（仅一条音轨）',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all ihren Tonspuren, auch Discord und Mikrofon.':
        '通话中的所有人都必须同意录制 – 文件会连同所有音轨一起上传，包括 Discord 和麦克风。',
    'Hintergrund':
        '背景',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.':
        '在 OBS 中有自己声源的其他程序（例如 Spotify、浏览器） – OBS 音轨 5。Windows 的桌面音频也包含 DBD 和 Discord，只在音轨 1 上。',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.':
        '即时片段中，在 OBS 中有自己声源的其他程序（例如 Spotify、浏览器）的声音 – OBS 音轨 5。',
    'Tonquelle angelegt: {name}':
        '已创建声源：{name}',
    'Farming-Aufnahmen löschen nach':
        '刷分录像删除时间',
    'nie':
        '从不',
    '{n} Tagen':
        '{n} 天',
    'Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}':
        '已删除旧的刷分录像（超过 {days} 天）：{n}',
    '{name} – keine Quelle':
        '{name} – 无声源',
    '{name} – in OBS aus':
        '{name} – 在 OBS 中已关闭',
    'In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf Spur 5.':
        'OBS 在此录像中没有背景声源。对于 Spotify、浏览器等，请在 OBS 中为每个程序添加一个应用程序音频采集，程序会将其放到音轨 5。',
    'Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen ausgeschaltet.':
        '录制时，此声源已在“设置 → 录像”中关闭。',
    'Tonquelle {name} hört jetzt auf {exe}':
        '声源 {name} 现在采集 {exe}',
    'Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}':
        '在音轨 5（背景）上，而非与游戏/Discord/麦克风一起：{names}',
    'Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.':
        '整个录像中音轨 {n} 上听不到任何声音。',
    'Tonquelle zur Szene „{scene}“ hinzugefügt: {name}':
        '已将声源添加到场景“{scene}”：{name}',
    'Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        '已在场景“{scene}”中重新显示声源：{name}',
    '{name} (Spur {n})':
        '{name}（音轨 {n}）',
    'Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        '此录像中无声：{names}，OBS 在这些音轨上没有录到任何内容。请在 OBS 中检查：声源在正在录制的场景中、未静音、已勾选音轨。',
    '{name} – still':
        '{name} – 无声',
    'Nur der Ton von Dead by Daylight – OBS-Spur 2.':
        '只有 Dead by Daylight 的声音 – OBS 音轨 2。',
    'Match nicht gestartet':
        '对局未开始',
    'Unbekannte Map':
        '未知地图',
    'Wiederholungspuffer in OBS läuft nicht':
        'OBS 的回放缓存未运行',
    'Übriger Desktop-Ton':
        '其他桌面声音',
    'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8 保存 OBS 的回放缓存，并将其最后几秒作为 MP4 放入“Clips”文件夹，画面不重新编码，几秒钟即可完成。音轨 1 是下面选择的混音（在任何地方都能播放），其后是缓存自身的音轨，供片段编辑器使用。回放缓存需要在 OBS 中设置。F8 仍会在对局录像中设置标记。',
    'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.':
        '程序在当前 OBS 场景中为 DBD 和 Discord 各创建一个应用程序音频采集（一次），并根据选择将声源静音或取消静音，在 DBD 启动时以及此处每次更改时（对局中途也会）。采集由 OBS 完成，程序不接触 DBD。需要 OBS 28 或更新版本。',
    'Ton des Spiels in der Aufnahme.':
        '录像中的游戏声音。',
    'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '你在电脑上听到的所有声音（音乐、浏览器、系统声音，也包括 Discord） – OBS 的“桌面音频”源。通话中的所有人都必须同意录制。',
    'Als Farming markieren':
        '标记为刷分',
    'Grund':
        '原因',
    'Ist Farming':
        '是刷分',
    'Kein Farming':
        '不是刷分',
    'Alle als Farming':
        '全部设为刷分',
    'Alle ignorieren':
        '全部忽略',
    'Custom Game, laut Stats-Seite öffentlich':
        '自定义对局，统计页面上为公开比赛',
    'kurze Serie, gleicher Gegner':
        '短时间对局，同一对手',
    '{n} Runden bleiben normale Runden (kein Farming).':
        '{n} 局保持为普通对局（不是刷分）。',
    'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.':
        '将列表中的每一局标记为刷分对局（会先询问），相当于对每一局点击“是刷分”。',
    'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.':
        '不再建议列表中的任何对局，它们保持原样。',
    'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.':
        '列表中标记的对局是刷分对局（不再是自定义对局）；它们的录像会移到“Farming”文件夹。撤回：在“最近对局”下使用“刷分开/关”。',
    'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.':
        '列表中标记的对局是普通对局，它们保持原样，且不再被建议。',
    'Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB.':
        'Discord：无 Nitro 10 MB，Nitro Basic 50 MB，Nitro 500 MB。',
    'Format':
        '格式',
    'Für Discord (passt unter die Zielgrösse)':
        '适用于 Discord（不超过目标大小）',
    'Gespeichert: {file} ({mb} MB)':
        '已保存：{file}（{mb} MB）',
    'Ignorieren':
        '忽略',
    'Runden nicht geändert: {error}':
        '对局未更改：{error}',
    'Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück.':
        '只播放片段本身，然后跳回其开头。',
    'Zeigt den zuletzt gespeicherten Clip im Explorer.':
        '在资源管理器中显示上次保存的片段。',
    '{n} Runden als Farming markiert.':
        '已将 {n} 局标记为刷分。',
    '{n} Runden als Farming-Runden markieren?':
        '要将 {n} 局标记为刷分对局吗？',
    '{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.':
        '{n} 局看起来像刷分：{reasons}。最近一局：{map}，{when}。',
    '{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 so erkannt)':
        '{n} 局保存为自定义对局，但在统计页面上是公开比赛（1.5.5 之前是这样读取的）',
    '{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter':
        '{n} 局连续对同一人物的短对局（最多 {min} 分钟）',
    '{n} mit allen vier Punktekategorien voll':
        '{n} 局四个得分类别全满',
    'alle vier Punktekategorien voll':
        '四个得分类别全满',
    'Farming?':
        '刷分？',
    'Runden sehen nach Farming aus':
        '局看起来像刷分',
    'Farming prüfen …':
        '检查刷分…',
    'Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming aussehen – dort markieren oder ignorieren.':
        '打开统计概览，其中有一行说明这些对局为何看起来像刷分，可在那里标记或忽略它们。',
    'etwa {mb} MB':
        '约 {mb} MB',
    'wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB':
        '将变为 {h}p {fps} fps，≈ {kbps} kbit/s，小于 {mb} MB',
    '≤ {n} MB':
        '≤ {n} MB',
    '▶ Clip ansehen':
        '▶ 观看片段',
    'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.':
        '将所有这些对局标记为刷分对局（不再是自定义对局）；它们的录像会移入“Farming”文件夹。逐个撤回：在“最近对局”下使用“刷分开/关”。',
    'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.':
        '不再建议这些对局，它们保持原样。',
    'Alle':
        '全部',
    'BP/h':
        '血点/时',
    'BP/h mit Wartezeit':
        '血点/时（含等待）',
    'Bloodpoints':
        '血点',
    'Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; „Farming ausblenden“ rechnet hier ohne Farming-Runden.':
        '来自统计页面的血点。血点/时 = 对局中每小时；含等待 = 对局和匹配合计每小时。仅刷分获得的血点见“刷分”选项卡；“隐藏刷分”会在此处排除刷分对局。',
    'Bloodpoints pro Stunde':
        '每小时血点',
    'Summe':
        '总计',
    'mit Wartezeit {bp}':
        '含等待 {bp}',
    'Rekorde':
        '记录',
    'Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. Eine Sitzung endet nach 45 Minuten ohne Runde.':
        '连胜按时间顺序统计带统计页面结果的对局，“当前”是所选范围内最新对局的连胜。最佳周至少需要 {n} 局有结果的对局。45 分钟内没有对局即视为一次游戏结束。',
    'Noch keine Runden in dieser Auswahl.':
        '此筛选范围内还没有对局。',
    'aktuell {n}':
        '当前 {n}',
    'zuletzt {date}':
        '最近 {date}',
    'Ø {kills} Kills · {n} Runden als {killer}':
        '平均 {kills} 击杀 · 作为 {killer} {n} 局',
    '{share} entkommen · {n} Runden gegen {killer}':
        '{share} 逃脱 · 对阵 {killer} {n} 局',
    'Entkommen-Serie {n}':
        '逃脱连胜 {n}',
    'Entkommen-Serie':
        '逃脱连胜',
    'Beste Woche als Killer':
        '杀手最佳周',
    'ab {date} · {n} Runden':
        '从 {date} 起 · {n} 局',
    'ab {n} Killer-Runden in einer Woche':
        '一周内至少 {n} 局杀手对局',
    'Beste Woche als Survivor':
        '幸存者最佳周',
    'ab {n} Survivor-Runden in einer Woche':
        '一周内至少 {n} 局幸存者对局',
    'Meiste Runden an einem Tag':
        '单日最多对局',
    'Längste Sitzung':
        '最长游戏时段',
    'Längste Runde':
        '最长对局',
    'Auch Lobby, Suche und Menü anzeigen':
        '也显示大厅、匹配和菜单',
    'In der Lobby':
        '在大厅中',
    'Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.':
        '关闭 = 状态只在对局中显示；否则 DBD 运行时还会显示“正在匹配对局”“在大厅中”和“在菜单中”。',
    'Ø pro Runde':
        '每局平均',
    'BP/h im Match':
        '对局中血点/时',
    'Spielzeit laut Stats-Seite':
        '来自统计页面的游戏时长',
    'Match und Suche zusammen':
        '对局和匹配合计',
    'Beste Runde':
        '最佳对局',
    'Ø BP als Killer':
        '杀手平均血点',
    'Ø BP als Survivor':
        '幸存者平均血点',
    '{when}: Ø {bp} BP · {n} Runden · Summe {sum}':
        '{when}：平均 {bp} 血点 · {n} 局 · 总计 {sum}',
    'Ø Bloodpoints pro Runde {per}':
        '每局平均血点{per}',
    'Keine Runden mit Bloodpoints in dieser Auswahl.':
        '此筛选范围内没有带血点的对局。',
    'Verpixelt':
        '像素化',
    'Verwischt':
        '模糊',
    'Schwarz':
        '黑色',
    'Zensieren':
        '打码',
    'Beim Speichern anwenden':
        '保存时应用',
    'Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das Bild neu kodiert, auch im Format „Schnell“).':
        '保存的片段中这些框会被遮盖（为此会重新编码画面，即使是“快速”格式）。',
    'Kasten zeichnen':
        '绘制框',
    'Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        '在画面上拖出一个区域；框可以移动，并可拖动边框调整大小。再按一次结束该工具。',
    'Namen links unten':
        '左下角名称',
    'Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        '在 DBD 显示幸存者名称的位置（游戏画面左下角）放置一个框，需要时可移动。',
    'Kasten entfernen':
        '移除框',
    'Entfernt den markierten Kasten (Taste Entf).':
        '移除标记的框（Del 键）。',
    'Alle entfernen':
        '全部移除',
    'Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ lässt dich einen aufziehen.':
        '还没有框。“名字”会在幸存者名称上放一个框，“绘制框”可以让你拖出一个框。',
    '{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.':
        '{n} 个框 – 拖动 = 移动，拖动边框 = 大小，点击 = 标记。',
    '{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.':
        '已记住 {n} 个框，它们也会应用到下一个片段。',
    'mit Zensur neu kodiert (wie „Genau“)':
        '为打码而重新编码（与“精确”相同）',
    'Retusche (aus der Umgebung übermalt)':
        '修饰（用周围画面覆盖）',
    'Spotify':
        'Spotify',
    '„Als nächstes“ aus Spotify in der Musikkarte zeigen':
        '在音乐卡片上显示 Spotify 的“接下来播放”',
    'Client-ID':
        '客户端 ID',
    'Developer-Dashboard öffnen':
        '打开开发者仪表板',
    'Mit Spotify verbinden':
        '连接 Spotify',
    'Spotify-Verbindung trennen':
        '断开 Spotify',
    'Spotify: öffne die Anmeldung im Browser …':
        'Spotify：正在浏览器中打开登录页面…',
    'YouTube':
        'YouTube',
    'Privat':
        '私享',
    'Nicht gelistet':
        '不公开',
    'Öffentlich':
        '公开',
    'Client-Secret':
        '客户端密钥',
    'Sichtbarkeit':
        '可见性',
    'Clips automatisch auf YouTube hochladen':
        '自动将片段上传到 YouTube',
    'Google Cloud Console öffnen':
        '打开 Google Cloud 控制台',
    'Client-Datei laden …':
        '加载客户端文件…',
    'Client-Datei laden':
        '加载客户端文件',
    'Client-Datei von Google laden':
        '加载 Google 的客户端文件',
    'Das ist keine Client-Datei von Google ({error}).':
        '这不是 Google 的客户端文件（{error}）。',
    'YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.':
        'YouTube：已从 {file} 读取客户端 ID 和客户端密钥，现在请点击“连接 YouTube”。',
    'YouTube: Client-Daten aus {file} übernommen.':
        'YouTube：已从 {file} 读取客户端数据。',
    'Datei zu gross':
        '文件过大',
    'nicht lesbar: {error}':
        '无法读取：{error}',
    'kein JSON: {error}':
        '不是 JSON：{error}',
    'kein JSON-Objekt':
        '不是 JSON 对象',
    'OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen':
        'OAuth 客户端类型为“Web application”，请在 Cloud 控制台中创建“Desktop app”类型的客户端',
    'kein Abschnitt „installed“':
        '没有“installed”部分',
    'Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com':
        '缺少客户端 ID，或其不以 .apps.googleusercontent.com 结尾',
    'Client-Secret fehlt':
        '缺少客户端密钥',
    'Mit YouTube verbinden':
        '连接 YouTube',
    '{n} warten, bis ihr Aufnahmeordner wieder gewählt ist':
        '{n} 个在等待重新选择其录像文件夹',
    'Uploads anderer Ordner herausnehmen …':
        '移除其他文件夹的上传 …',
    'Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die Dateien selbst bleiben.':
        '这些上传属于另一个录像文件夹，会等到重新选择该文件夹。确认后将它们全部移出队列；文件本身会保留。',
    'Uploads anderer Ordner':
        '其他文件夹的上传',
    '{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? Die Dateien selbst bleiben, wo sie sind.':
        '{n} 个上传在等待重新选择其录像文件夹。\n\n全部移出队列吗？文件本身会留在原处。',
    'Herausnehmen':
        '移除',
    'YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.':
        'YouTube：已将其他文件夹的 {n} 个上传移出队列。',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder in der Warteschlange.':
        'YouTube：尚未保存。如果 Fog Scout 在此之前退出，下次启动时它们会重新出现在队列中。',
    'dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner':
        '同一文件已在等待，来自另一个录像文件夹',
    'YouTube-Verbindung trennen':
        '断开 YouTube',
    'Auf YouTube hochladen':
        '上传到 YouTube',
    'YouTube-Link kopieren':
        '复制 YouTube 链接',
    'Auf YouTube öffnen':
        '在 YouTube 上打开',
    'YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen.':
        'YouTube：请输入客户端 ID（…apps.googleusercontent.com）和客户端密钥。',
    'YouTube: öffne die Anmeldung im Browser …':
        'YouTube：正在浏览器中打开登录页面…',
    'Hochgeladen: {file}':
        '已上传：{file}',
    'YouTube: nicht hochgeladen – {file}: {why}':
        'YouTube：未上传 – {file}：{why}',
    'YouTube: in die Warteschlange – {file}':
        'YouTube：已加入队列 – {file}',
    'YouTube-Link kopiert.':
        '已复制 YouTube 链接。',
    'Clip: {what}':
        '片段：{what}',
    'Dauer {d}':
        '时长 {d}',
    'Aufgenommen mit Fog Scout':
        '用 Fog Scout 录制',
    'keine Upload-Sitzung erhalten':
        '未收到上传会话',
    'Antwort ohne Video-ID':
        '回复中没有视频 ID',
    'nicht angemeldet':
        '未登录',
    'Datei nicht gefunden':
        '未找到文件',
    'Aufnahmeordner nicht da':
        '录像文件夹不存在',
    'YouTube: aus':
        'YouTube：关闭',
    'YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken.':
        'YouTube：未连接，请点击“连接 YouTube”。',
    'Mit YouTube verbunden – du kannst dieses Fenster schliessen.':
        '已连接 YouTube，你可以关闭此窗口。',
    'Google hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Google 拒绝了登录，你可以关闭此窗口。',
    'YouTube: Anmeldung nicht möglich – {error}':
        'YouTube：无法登录 – {error}',
    'YouTube: Browser nicht geöffnet – {error}':
        'YouTube：未打开浏览器 – {error}',
    'YouTube: Anmeldung abgelehnt ({error})':
        'YouTube：登录被拒绝（{error}）',
    'YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als „Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen.':
        'YouTube：Google 未提供长期令牌，请在 Cloud 控制台中将 OAuth 客户端创建为“Desktop app”，并发布同意屏幕。',
    'YouTube: verbunden':
        'YouTube：已连接',
    'YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube：登录已过期，请再次点击“连接 YouTube”。',
    'YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind':
        'YouTube：{n} 个在队列中，等待大厅和对局结束',
    'YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, neuer Versuch ab {when}':
        'YouTube：{n} 个在队列中，你的频道已达到每日上传上限，将于 {when} 重试',
    'YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}':
        'YouTube：{n} 个在队列中，每日配额已用完，将于 {when} 继续',
    'YouTube: lädt hoch ({pct} %)':
        'YouTube：正在上传（{pct} %）',
    'YouTube: hochgeladen':
        'YouTube：已上传',
    'YouTube: hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube：已上传，但未放入播放列表 – {why}',
    'YouTube: nicht hochgeladen – {why}':
        'YouTube：未上传 – {why}',
    'YouTube: hochgeladen – {file}':
        'YouTube：已上传 – {file}',
    'YouTube: {error} – neuer Versuch in {s} s':
        'YouTube：{error}，{s} 秒后重试',
    'YouTube: {n} in der Warteschlange – {why}':
        'YouTube：{n} 个在队列中 – {why}',
    'Uploads in Playlists einsortieren':
        '将上传内容归入播放列表',
    'Playlists laden':
        '加载播放列表',
    'Clips in':
        '片段放入',
    'Runden in':
        '对局放入',
    'YouTube: lade Playlists …':
        'YouTube：正在加载播放列表…',
    'YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken.':
        'YouTube：请先勾选“将上传内容归入播放列表”。',
    'YouTube: {n} Playlists geladen – im Kasten auswählen':
        'YouTube：已加载 {n} 个播放列表，请在框中选择',
    'YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen':
        'YouTube：频道上没有播放列表，请先在 YouTube 上创建一个',
    'YouTube: Playlists nicht geladen – {why}':
        'YouTube：未加载播放列表 – {why}',
    'YouTube: {file} in die Playlist einsortiert':
        'YouTube：{file} 已归入播放列表',
    'YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube：{file} 已上传，但未放入播放列表 – {why}',
    'Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken':
        '缺少权限，请再次点击“连接 YouTube”',
    'YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.':
        'YouTube：已连接。如需使用播放列表，请再次点击“连接 YouTube”。',
    'Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur Playlists auflisten und Video einsortieren.':
        '上传后，每个视频都会放入所选的播放列表，片段和对局分开设置，两者也可以相同。需要 Google 的“管理你的 YouTube 账号”权限，而不仅是“上传视频”：勾选后请再次点击“连接 YouTube”。程序仅用它来列出播放列表和将视频归入其中。',
    'Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue Playlists legst du auf YouTube an und lädst die Liste danach neu.':
        '从 YouTube 获取你的播放列表（1 个单位）并填入两个选项。在 YouTube 上创建新播放列表后，请重新加载列表。',
    'YouTube: Fehler – {error}':
        'YouTube：错误 – {error}',
    'Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.':
        '每个新片段（F8 和来自编辑器的）都会加入队列，并在你既不在大厅也不在对局中时上传到你的频道，可见性按右侧设置，默认为私享。对局只在你要求时上传（在“录像”下右键单击）。Google 每天允许上传 100 次，你的频道可能另有每日上限；其余的等到第二天。文件保留在磁盘上。“遮住名称”开启时，只会上传一份遮住了幸存者列表、顶部中间的名称以及你的框的副本。该副本在 DBD 关闭时制作。',
    'Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, „YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID und -Secret hier einfügen.':
        '在浏览器中打开 Google Cloud 控制台的凭据页面：创建项目，启用“YouTube Data API v3”，创建“Desktop app”类型的 OAuth 客户端，将客户端 ID 和密钥粘贴到这里。',
    'Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt sich der Zugriff ebenfalls entfernen.':
        '清除这台电脑上的 Google 授权；队列会等到你重新连接。也可以在你的 Google 账号中“安全性 → 第三方应用”下移除访问权限。',
    'Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent reicht; der Link erscheint danach im Rechtsklick-Menü.':
        '将标记的文件加入 YouTube 队列（可见性按设置，默认私享）。当你既不在大厅也不在对局中且每日配额允许时上传；之后链接会出现在右键菜单中。',
    'Spotify: Client-ID sieht falsch aus – erwartet werden 32 Zeichen aus 0–9 und a–f (Dashboard → deine App → Settings → Basic Information → Client ID).':
        'Spotify：客户端 ID 似乎有误，应为 32 个由 0–9 和 a–f 组成的字符（仪表板 → 你的应用 → Settings → Basic Information → Client ID）。',
    'ALS NÄCHSTES':
        '接下来播放',
    'Unter dem Lied':
        '歌曲下方',
    'Rechts neben dem Lied':
        '歌曲右侧',
    'Als nächstes':
        '接下来播放',
    'Anzahl Titel':
        '显示曲目数',
    'Die Liste kommt aus Spotify – einrichten unter Einstellungen → Verbindungen → Spotify.':
        '该列表来自 Spotify，请在“设置 → 连接 → Spotify”中设置。',
    'Spotify: aus':
        'Spotify：关闭',
    'Spotify: Client-ID fehlt – im Developer-Dashboard anlegen und hier eintragen.':
        'Spotify：缺少客户端 ID，请在开发者仪表板中创建并在此输入。',
    'Spotify: nicht verbunden – „Mit Spotify verbinden“ klicken.':
        'Spotify：未连接，请点击“连接 Spotify”。',
    'Spotify: Anmeldung im Browser offen – dort bei Spotify anmelden und zustimmen …':
        'Spotify：登录页面已在浏览器中打开，请在那里登录 Spotify 并同意…',
    'Spotify: Port {port} ist belegt – Anmeldung nicht möglich.':
        'Spotify：端口 {port} 已被占用，无法登录。',
    'Spotify: Browser konnte nicht geöffnet werden ({error})':
        'Spotify：无法打开浏览器（{error}）',
    'Spotify: Anmeldung fehlgeschlagen ({error})':
        'Spotify：登录失败（{error}）',
    'Spotify: Anmeldung abgelehnt ({error})':
        'Spotify：登录被拒绝（{error}）',
    'Spotify: keine Antwort vom Browser – Anmeldung abgebrochen.':
        'Spotify：浏览器没有响应，登录已取消。',
    'Spotify: verbunden':
        'Spotify：已连接',
    'Spotify: Anmeldung abgelaufen – bitte neu verbinden.':
        'Spotify：登录已过期，请重新连接。',
    'Spotify: kein Zugriff ({error}) – ist dein Spotify-Konto in der Developer-App unter „User Management“ eingetragen?':
        'Spotify：无权访问（{error}），你的 Spotify 账号是否已列在开发者应用的“User Management”中？',
    'Spotify: Fehler – {error}':
        'Spotify：错误 – {error}',
    'Spotify: Kontingent der Developer-App aufgebraucht – „Als nächstes“ pausiert bis {time}.':
        'Spotify：开发者应用的配额已用完，“接下来播放”暂停至 {time}。',
    'keine Antwort mit Token':
        '回复中没有令牌',
    'Mit Spotify verbunden – du kannst dieses Fenster schliessen.':
        '已连接 Spotify，你可以关闭此窗口。',
    'Spotify hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Spotify 拒绝了登录，你可以关闭此窗口。',
    'Die nächsten Titel deiner Spotify-Warteschlange unter oder neben dem laufenden Lied. Braucht eine eigene App im Spotify-Developer-Dashboard (Client-ID) und einmal die Anmeldung im Browser; nur solange Spotify spielt.':
        '在当前歌曲下方或旁边显示 Spotify 队列中的下几首曲目。需要你在 Spotify 开发者仪表板中自己创建一个应用（客户端 ID），并在浏览器中登录一次；仅在 Spotify 播放时有效。',
    'Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie unten angegeben eintragen, die Client-ID kopieren und links einfügen.':
        '在浏览器中打开 developer.spotify.com/dashboard：点击“Create app”，输入下面给出的重定向 URI，复制客户端 ID 并粘贴到左侧。',
    'Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst lässt sich die App unter Konto → Apps ebenfalls entfernen.':
        '清除这台电脑上的 Spotify 授权；列表将消失。也可以在 Spotify 中“账户 → 应用”下移除该应用。',
    'Alle Arten':
        '所有类型',
    'Art':
        '类型',
    'Clip abspielen':
        '播放片段',
    'Clip im Editor öffnen …':
        '在编辑器中打开片段…',
    'Im Editor öffnen …':
        '在编辑器中打开…',
    'Datei kopieren (zum Einfügen)':
        '复制文件（用于粘贴）',
    'Zur Runde springen':
        '转到对局',
    'Farming-Runde':
        '刷分对局',
    'Datei fehlt: {file}':
        '文件缺失：{file}',
    '{file} kopiert – mit Strg+V z. B. in Discord einfügen.':
        '已复制 {file}，可用 Ctrl+V 粘贴，例如粘贴到 Discord 中。',
    'Die Aufnahme dieser Runde gibt es nicht mehr.':
        '此对局的录像已不存在。',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start.':
        '缺少 ffmpeg（imageio-ffmpeg 包），start.bat 会在下次启动时安装它。',
    'Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, zensieren, Ton mischen. Gespeichert wird ein neuer Clip, der alte bleibt.':
        '在片段编辑器中打开标记的片段（F8 即时片段也可以）：裁剪、打码、混音。会保存为新片段，旧片段保留。',
    'Clip fehlt: {file}':
        '片段缺失：{file}',
    'Keine Videodatei: {file}':
        '不是视频文件：{file}',
    'Clip gelöscht: {file}':
        '片段已删除：{file}',
    'Clip im Explorer zeigen':
        '在资源管理器中显示片段',
    'Clip löschen':
        '删除片段',
    'Clip nicht gelöscht ({error}): {file}':
        '片段未删除（{error}）：{file}',
    'Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“.':
        '没有录像文件夹，片段保存在其“Clips”文件夹中。',
    'Länge':
        '时长',
    'Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel.':
        '还没有片段：对某一局使用“编辑片段…”，或在游戏中按 F8。',
    'Sofort-Clip':
        '即时片段',
    'Sofort-Clips (F8)':
        '即时片段（F8）',
    'Standbild':
        '静帧',
    'Standbilder':
        '静帧',
    '{n} von {total} Clips':
        '{n}/{total} 个片段',
    'Spielt den markierten Clip im Standard-Player von Windows ab.':
        '用 Windows 默认播放器播放标记的片段。',
    'Öffnet den Explorer mit dem markierten Clip.':
        '打开资源管理器并选中标记的片段。',
    'Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm selbst angelegt hat.':
        '从驱动器中删除标记的片段，会先询问。仅限程序自己生成的文件。',
    'Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.':
        '在资源管理器中打开录像旁边的“Clips”文件夹。',
    'Clips':
        '片段',
    'Graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        '黑边中的灰线 = 边界（关闭），拖动其中一条即可开启',
    'mit kurzer Meldung':
        '带简短通知',
    'Clip wird gespeichert …':
        '正在保存片段…',
    'Die letzten {n} s aus dem Puffer von OBS':
        'OBS 缓存中的最后 {n} 秒',
    'Clip gespeichert':
        '片段已保存',
    '{n} s · im Tab Aufnahmen → Clips':
        '{n} 秒 · 位于“录像 → 片段”选项卡',
    'Kein Clip':
        '没有片段',
    'Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; nimmt nie den Fokus.':
        '为即时片段（F8）在右下角显示一个小通知窗口：“正在保存片段…”，然后是“片段已保存”或失败原因。在游戏中也会显示，没有声音；从不抢占焦点。',
    'Grenzen oben und unten in den schwarzen Balken':
        '黑边顶部和底部的边界',
    'Grenzen zurücksetzen':
        '重置边界',
    'Links und rechts gleich':
        '左右相同',
    'In jedem schwarzen Balken (links und rechts) eine Linie oben und eine unten: Karte, Systemwerte, Heute und Musik bleiben dazwischen – z. B. frei für eine FPS-Anzeige oder Benachrichtigungen. Die Karte wird bei Bedarf kleiner.':
        '每条黑边（左侧和右侧）顶部和底部各有一条线：地图、系统数值、今日和音乐都保持在两线之间，例如为 FPS 计数器或通知留出空间。需要时地图会缩小。',
    'Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.':
        '拖动一条线时，另一条黑边中的同一条线会一起移动。',
    'Setzt alle vier Linien auf 8 % vom Rand zurück.':
        '将四条线都恢复到距边缘 8 % 的位置。',
    'Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.':
        '深灰色底面，带浅色边缘，在游戏中也一样。',
    'Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken sichtbar. Gilt auch im Spiel.':
        '深灰色底面，地图形状在黑边上保持可见。在游戏中也一样。',
    'Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt auch im Spiel.':
        '深丁香紫色，带丁香紫色边缘，接近原始颜色，在游戏中也一样。',
    'Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.':
        '透明底面，带深色边缘，在游戏中也一样。',
    'Grau':
        '灰色',
    'Grau mit Rand':
        '灰色带边缘',
    'Lila dunkel':
        '深丁香紫',
    'Lila transparent':
        '丁香紫透明',
    'Lila Boden, halb durchsichtig – gilt auch im Spiel.':
        '丁香紫底面，半透明，在游戏中也一样。',
    'Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe unsichtbar.':
        '重要：在 DBD 的“设置 → 图像”中将显示模式选择为“窗口化全屏”。在独占全屏模式下，Windows 无法在游戏上方显示窗口，地图将不可见。',
    # FSC-0025: the admin helper answers with its exit code; what each means
    'Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. Die hosts-Datei ist unverändert (Code {code}).':
        '程序与辅助程序不匹配。请关闭 Fog Scout 并重新启动。hosts 文件未更改（代码 {code}）。',
    'Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert (Code {code}).':
        'Windows 拒绝访问 hosts 文件（杀毒软件？）。文件未更改（代码 {code}）。',
    'Die hosts-Datei wurde nicht gefunden (Code {code}).':
        '未找到 hosts 文件（代码 {code}）。',
    'Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code}).':
        '另一个程序正在使用 hosts 文件。文件未更改（代码 {code}）。',
    'Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert (Code {code}).':
        '无法创建 hosts 文件的备份。hosts 文件未更改（代码 {code}）。',
    'Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code}).':
        '写入前出错。hosts 文件未更改（代码 {code}）。',
    'Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code}).':
        '无法创建备份：hosts 文件旁边有 {name}，而它不是普通文件。hosts 文件未更改（代码 {code}）。',
    'Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. Fog Scout hat nichts geschrieben (Code {code}).':
        '另一个程序刚刚更改了 hosts 文件。请重新应用。Fog Scout 未写入任何内容（代码 {code}）。',
    'Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code}).':
        '写入中断。hosts 文件可能已被部分更改（代码 {code}）。',
    'Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom Virenschutz oder einem anderen Programm (Code {code}).':
        'hosts 文件在写入后立即又被更改，可能是杀毒软件或其他程序所为（代码 {code}）。',
    'Die hosts-Datei wurde geschrieben, liess sich danach aber nicht prüfen (Code {code}).':
        'hosts 文件已写入，但之后无法检查（代码 {code}）。',
    'Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code}).':
        '开始写入后出错。hosts 文件的状态不明（代码 {code}）。',
    'Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert wurde, ist unklar.':
        '无法确定辅助程序是如何结束的。hosts 文件是否已更改尚不清楚。',
    'Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert wurde, ist unklar.':
        '辅助程序意外结束（代码 {code}）。hosts 文件是否已更改尚不清楚。',
    'Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.':
        '辅助程序仍在运行。完成后结果会显示在这里。',
    'Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei gesperrt.':
        '允许：{names}。\n\n其他所有 DBD 服务器区域将在 Windows hosts 文件中被屏蔽。',
    'Windows fragt gleich nach Administratorrechten.':
        'Windows 会请求管理员权限。',
    'Aufbau der Match-Daten speichern':
        '保存比赛数据的结构',
    'Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das Programm zusätzlich auswerten könnte.':
        '打开统计页面，让用户脚本将其比赛数据的结构在下载文件夹中保存一次：只有字段名和类型，没有数值。这能显示程序还可以使用哪些数据。',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach „{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "统计页面将在浏览器中打开。用户脚本（版本 {n} 或更新）随后会将“{file}”放入下载文件夹：只有页面所发送字段的名称和类型，没有数值、名称或 ID。程序不读取此文件；你可以把它提供出去，以决定还应采用哪些字段。较旧的用户脚本：请先点击“安装脚本”。",
    'Gegner':
        '对手',
    'Charakter':
        '人物',
    'Begegnungen':
        '遭遇次数',
    'Geopfert':
        '献祭',
    'Getötet':
        '被杀',
    'Aufgegeben':
        '放弃',
    'Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen.':
        '来自统计页面：作为杀手时是与你对局的幸存者及其比赛结局，作为幸存者时是杀手及你的比赛结局。“被杀” = 被杀手直接杀死（例如处决），“放弃”包括中途离开的比赛。“干净平均击杀”只统计没有幸存者放弃或离开的比赛。“刷分” = 刷分对局中的遭遇，“遭遇次数”不包括这些。',
    'Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.':
        '此筛选范围内还没有带统计页面数据的对局。',
    'Schnellste 4K':
        '最快 4 杀',
    '{n} von {total} Runden':
        '{total} 局中 {n} 局',
    '{n} Survivor':
        '{n} 名幸存者',
    'Ø Kills ohne Aufgaben':
        '干净平均击杀',
    'OBS mit DBD starten, falls es noch nicht läuft':
        'DBD 启动时如果 OBS 尚未运行则启动 OBS',
    'OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS 已启动但无法连接，请在 OBS 的“工具 → WebSocket 服务器设置”中启用服务器并检查端口/密码。（{error}）',
    'OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio).':
        '未找到 OBS，请自行启动 OBS（已在 Program Files\\obs-studio 中查找）。',
    'OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.':
        '请自行启动 OBS – Fog Scout 以管理员身份运行，不会以此权限启动 OBS。',
    'OBS konnte nicht gestartet werden: {error}':
        '无法启动 OBS：{error}',
    'OBS wird gestartet …':
        '正在启动 OBS…',
    'OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS 已打开但无法连接，请在 OBS 的“工具 → WebSocket 服务器设置”中启用服务器并检查端口/密码。（{error}）',
    'Builds':
        '配装',
    'Build (4 Perks)':
        '配装（4 个技能）',
    'Perk':
        '技能',
    'Add-on':
        '附加品',
    'Opfergabe':
        '祭品',
    'Kraft/Item':
        '能力/道具',
    'ohne':
        '不带',
    'Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.':
        '结果：作为杀手为平均击杀数，作为逃生者为逃脱比例；旁边是不含该项的对局的同一数值。配装和技能组合至少需要 {n} 局。徽章：0（无）到 4（彩虹），满分 = {max} 分。',
    'Event-Modus':
        '活动模式',
    'keins':
        '无',
    'Bronze':
        '铜',
    'Silber':
        '银',
    'Gold':
        '金',
    'Iri':
        '虹彩',
    'Emblem':
        '徽章',
    'Ø Stufe':
        '平均等级',
    'Punktekategorie':
        '分数类别',
    'Ø Punkte':
        '平均分数',
    'voll':
        '满',
    'Killer-Wertung: {list}':
        '杀手评分：{list}',
    "Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "此筛选范围内还没有带配装的比赛。统计页面从用户脚本版本 3 起会发送配装（设置 → 比赛数据 → 官方比赛数据 → “安装脚本”）。",
    'Alle Modi':
        '所有模式',
    '„{name}“ nicht mehr als Farming-Gegner':
        '“{name}”不再是刷分伙伴',
    '„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als Farming)':
        '将“{name}”设为刷分伙伴（与该人物的对局计为刷分）',
    '„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; Aufnahmen bleiben, wo sie sind).':
        '“{name}”现在计为刷分伙伴，{n} 局计为刷分（较早的也一样；录像保留在原位置）。',
    '„{name}“ gilt nicht mehr als Farming-Gegner.':
        '“{name}”不再计为刷分伙伴。',
    'Gegner & Builds':
        '对手和配装',
    'Maps, Server & PC':
        '地图、服务器和电脑',
    'Bloodpoints & Farming':
        '血点和刷分',
    'Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen – oder Rechtsklick.':
        '标记一个录像：播放、剪辑片段、保留、删除，或右键单击。',
    'Clip markieren: abspielen, im Editor öffnen, löschen – oder Rechtsklick.':
        '标记一个片段：播放、在编辑器中打开、删除，或右键单击。',
    'Filter{count}':
        '筛选{count}',
    'Filter zurücksetzen':
        '重置筛选',
    'Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und „Farming ausblenden“.':
        '将统计的所有筛选条件恢复为“全部”：时间段、角色、区域、杀手、地图、模式和“隐藏刷分”。',
    'Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie viele davon gerade filtern.':
        '显示或隐藏区域、杀手、地图、模式和“隐藏刷分”。数字表示当前有几项正在筛选。',
    'Noch keine Runden gespeichert':
        '尚未保存任何对局',
    'Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        '从地图横幅到对局结束（1 分钟起）计为一局，并会自动显示在这里。击杀、逃脱和血点来自统计页面，为此需要设置一次比赛数据。',
    'Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        '还没有录像，OBS 从下一个地图横幅起开始录制。对局显示在这里，片段（F8 或来自编辑器的）显示在“片段”选项卡中。',
    'Runden pro Tag – letzte {n} Tage':
        '每天对局数 – 最近 {n} 天',
    '{when}: {n} Runden ({k} Killer, {s} Survivor)':
        '{when}：{n} 局（{k} 局杀手，{s} 局幸存者）',
    '1 s ab Abspielkopf':
        '从播放头起 1 秒',
    '10 s ab Abspielkopf':
        '从播放头起 10 秒',
    '100 % = unverändert.':
        '100 % = 不变。',
    '3 s ab Abspielkopf':
        '从播放头起 3 秒',
    '5 s ab Abspielkopf':
        '从播放头起 5 秒',
    '9:16 (Hochformat)':
        '9:16（竖屏）',
    'Alle Bilder':
        '所有图片',
    'Alle Zeichnungen entfernen':
        '移除所有绘图',
    'Alles zurücksetzen':
        '全部重置',
    'Anderen Ordner …':
        '其他文件夹…',
    'Aufgenommen (F12)':
        '已截取（F12）',
    'Ausschnitt':
        '裁剪',
    'Ausschnitt {w}×{h}':
        '裁剪 {w}×{h}',
    'Bearbeitet':
        '已编辑',
    'Bearbeitete Bilder öffnen':
        '打开已编辑的图片',
    'Bild bearbeiten – {name}':
        '编辑图片 – {name}',
    'Bild bearbeiten …':
        '编辑图片…',
    'Bild gespeichert: {file}':
        '图片已保存：{file}',
    'Bild im Explorer zeigen':
        '在资源管理器中显示图片',
    'Bild nicht gespeichert: {error}':
        '图片未保存：{error}',
    'Speichert …':
        '正在保存…',
    'Bild nicht lesbar: {error}':
        '无法读取图片：{error}',
    'Bild speichern':
        '保存图片',
    'Der Clip beginnt aus Schwarz und mit leisem Ton.':
        '片段从黑屏开始，声音渐强。',
    'Der Clip endet in Schwarz, der Ton wird leiser.':
        '片段以黑屏结束，声音渐弱。',
    'Dick':
        '粗',
    'Dünn':
        '细',
    'Eigener Ordner':
        '自己的文件夹',
    'Eigener Ordner nicht gefunden: {path}':
        '未找到自己的文件夹：{path}',
    'Am Anfang einblenden':
        '淡入',
    'Am Ende ausblenden':
        '淡出',
    'Entfernt den markierten Kasten (Entf).':
        '移除标记的框（Del）。',
    'Entfernt die markierte Zeichnung (Entf).':
        '移除标记的绘图（Del）。',
    'Farbe':
        '颜色',
    'Farbe zurücksetzen':
        '重置颜色',
    'Frei':
        '自由',
    'Freihand':
        '手绘',
    'GIF (ohne Ton, für Chats)':
        'GIF（无声音，用于聊天）',
    'GIF {h}p, {fps} Bilder/s, ohne Ton':
        'GIF {h}p，{fps} 帧/秒，无声音',
    'Helligkeit':
        '亮度',
    'Helligkeit, Kontrast und Sättigung auf 100 %.':
        '亮度、对比度和饱和度恢复为 100 %。',
    'Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats).':
        'GIF 的高度，越小文件越小（Discord、聊天）。',
    'Im Bild einen Bereich aufziehen, der unkenntlich wird – Namen, Chat, Freundesliste. Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen.':
        '在图片中拖出一个区域使其无法辨认：名称、聊天、好友列表。框可以移动，并可拖动边框调整大小。',
    'Im Bild ziehen (Text: klicken). Eine Zeichnung anklicken markiert sie, ziehen verschiebt sie, am gestrichelten Rand ziehen ändert die Grösse, Entf löscht sie.':
        '在图片中拖动（文字：单击）。单击绘图可标记它，拖动可移动它，拖动虚线边框可调整大小，Del 删除它。',
    'Immer':
        '始终',
    'In Zwischenablage':
        '到剪贴板',
    'In die Zwischenablage kopiert – in Discord mit Strg+V einfügen.':
        '已复制到剪贴板，可在 Discord 中按 Ctrl+V 粘贴。',
    'Ohne schwarze Ränder':
        '去除黑边',
    'Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das Spielbild, „Kein Ausschnitt“ das ganze Bild.':
        '录像带有黑边：“去除黑边”只保存游戏画面，“不裁剪”保存整个画面。',
    'Kein Ausschnitt':
        '不裁剪',
    'Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, oder Steam speichert woanders („Anderen Ordner …“).':
        '未找到 DBD 的 Steam 截图文件夹：还没有用 F12 截图，或 Steam 保存在其他位置（“其他文件夹…”）。',
    'Kontrast':
        '对比度',
    'Kopiert das bearbeitete Bild – in Discord mit Strg+V einfügen (Strg+C).':
        '复制编辑后的图片，可在 Discord 中按 Ctrl+V 粘贴（Ctrl+C）。',
    'Kreis':
        '椭圆',
    'Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen':
        'Space 播放 · ←/→ 1 秒 · Shift 5 秒 · Ctrl 1 帧 · I/O 开始/结束 · A 片段 · M 标记 · Home/End 开头/结尾 · Del 移除框/绘图 · Esc 关闭',
    'Letzten Schritt zurücknehmen (Strg+Z).':
        '撤销上一步（Ctrl+Z）。',
    'Linie':
        '直线',
    'Links und rechts tauschen.':
        '左右交换。',
    'Mittel':
        '中',
    'Oben und unten tauschen.':
        '上下交换。',
    'Ordner mit deinen Screenshots':
        '你的截图文件夹',
    'Ordner nicht anlegbar: {error}':
        '无法创建文件夹：{error}',
    'PNG: verlustfrei · JPG: kleinere Datei.':
        'PNG：无损 · JPG：文件更小。',
    'Pfeil':
        '箭头',
    'Rahmen':
        '方框',
    'Rahmen bearbeiten':
        '编辑画框',
    'Rahmen im Bild ziehen, verschieben, an den Ecken ändern.':
        '在图片中拖动画框、移动它，或在角上调整它。',
    'Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        '在预览中移动画框，或拖动其角放大/缩小。再按一次结束该工具。',
    'Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen.':
        '从图片中裁出一个区域：9:16 用于 YouTube Shorts 和 TikTok，1:1 用于 Instagram。在预览中移动画框并拖动其角。',
    'Screenshots':
        '截图',
    'Sehr dick':
        '很粗',
    'Seitenverhältnis des Ausschnitts; den Rahmen im Bild verschieben und an den Ecken ziehen.':
        '裁剪的宽高比；在图片中移动画框并拖动其角。',
    'Speichert eine bearbeitete Kopie in Fog Scouts Ordner – das Original (z. B. im Screenshot-Ordner von Steam) bleibt unverändert (Strg+S).':
        '在 Fog Scout 的文件夹中保存一份编辑后的副本，原图（例如在 Steam 截图文件夹中）保持不变（Ctrl+S）。',
    'Steam (F12)':
        'Steam（F12）',
    'Steam-Ordner verwenden':
        '使用 Steam 的文件夹',
    'Strg+Z rückgängig · Strg+Y wiederholen · Strg+C kopieren · Strg+S speichern · Entf Markiertes löschen · Esc schliessen':
        'Ctrl+Z 撤销 · Ctrl+Y 重做 · Ctrl+C 复制 · Ctrl+S 保存 · Del 移除标记项 · Esc 关闭',
    'Strichstärke bzw. Textgrösse.':
        '线宽或文字大小。',
    'Sättigung':
        '饱和度',
    'Tempo':
        '速度',
    'Text':
        '文字',
    'Text für das Text-Werkzeug':
        '文字工具的文字',
    'Um 90° gegen den Uhrzeigersinn drehen.':
        '逆时针旋转 90°。',
    'Um 90° im Uhrzeigersinn drehen.':
        '顺时针旋转 90°。',
    'Verwirft alle Änderungen – das Original bleibt ohnehin unverändert.':
        '放弃所有更改，原图本来就保持不变。',
    'Wie der Bereich unkenntlich wird.':
        '使区域无法辨认的方式。',
    'Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des Abspielkopfs. Gilt für neue und für die markierte Zeichnung.':
        '绘图在片段中显示多长时间，从播放头起算。适用于新绘图和标记的绘图。',
    'Zeichnen':
        '绘图',
    'Zeichnung entfernen':
        '移除绘图',
    'Zeigt das zuletzt gespeicherte Bild im Explorer.':
        '在资源管理器中显示上次保存的图片。',
    'Zurückgenommenen Schritt wiederholen (Strg+Y).':
        '重做已撤销的步骤（Ctrl+Y）。',
    'Zuschneiden':
        '裁剪',
    'neu kodiert (wie „Genau“)':
        '已重新编码（与“精确”相同）',
    'normal':
        '普通',
    '{n} Abschnitt(e), {length} s':
        '{n} 个片段，{length} 秒',
    '{w} × {h} Pixel · Original bleibt unverändert':
        '{w} × {h} 像素 · 原图保持不变',
    '↶ Rückgängig':
        '↶ 撤销',
    '↷ Wiederholen':
        '↷ 重做',
    '⇅ Kippen':
        '⇅ 上下翻转',
    '⇆ Spiegeln':
        '⇆ 镜像',
    '⟲ Links drehen':
        '⟲ 向左旋转',
    '⟳ Rechts drehen':
        '⟳ 向右旋转',
    'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.':
        '在图片编辑器中打开标记的图片：裁剪、旋转、箭头和文字、打码、颜色。会保存一份副本，原图保留。',
    'Zeigt die Bilddatei im Explorer.':
        '在资源管理器中显示图片文件。',
    'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).':
        '打开存放已编辑图片的文件夹（录像旁边的 Screenshots，或 图片/Fog Scout）。',
    'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.':
        '显示你自己文件夹中的图片，例如 Steam 将未压缩的截图保存到另一个文件夹时。',
    'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).':
        '重新显示 Steam 的 DBD 文件夹中的截图（游戏中按 F12）。',
    'Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im Explorer zeigen – Doppelklick öffnet den Editor.':
        '单击图片：编辑（裁剪、绘图、打码）、在资源管理器中显示；双击打开编辑器。',
    'F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen.':
        '游戏中的 F12 是 Steam 的截图键；程序只读取 Steam 的文件夹。编辑后的图片是保存在录像旁边“Screenshots”文件夹中的副本。',
    '1 Bild':
        '1 张图片',
    '{n} Bilder':
        '{n} 张图片',
    '★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden':
        '★ 已保留（从不清理） · ⚑ 标记（对局中按 F8） · ▶ 已上传到 YouTube · 右键单击列标题：显示/隐藏列',
    'Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat':
        '来自编辑器的片段、即时片段（F8）和静帧，以及其所属对局 · ▶ 已上传到 YouTube · 只会删除程序自己生成的文件',
    'Status':
        '状态',
    'Schnell (ohne Neukodieren)':
        '快速（不重新编码）',
    'Genau (neu kodiert)':
        '精确（重新编码）',
    'Für Discord (Zielgrösse)':
        '适用于 Discord（目标大小）',
    'GIF (ohne Ton)':
        'GIF（无声音）',
    'Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als Video speichern.':
        'GIF 最长 {limit} 秒，此片段为 {seconds} 秒，请剪短或保存为视频。',
    'eine Aufnahme wurde inzwischen ersetzt': '其中一个录像在此期间被替换',
    'beim Beenden abgebrochen':
        '程序退出时已停止',
    'Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '更新已锁定：仍在保存片段。之后请再次点击“更新并重启”。',
    '(gerade {n})':
        '（现在 {n}）',
    'Aufnahme gestartet':
        '录制已开始',
    'Aufnahme läuft weiter':
        '录制已继续',
    'Aufnahme läuft weiter.':
        '录制已继续。',
    'Aufnahme pausieren/weiter':
        '暂停/继续录制',
    'Aufnahme pausiert':
        '录制已暂停',
    'Aufnahme pausiert.':
        '录制已暂停。',
    'Aufnahme starten':
        '开始录制',
    'Aufnahme starten/stoppen':
        '开始/停止录制',
    'Aufnahme stoppen':
        '停止录制',
    'Aufnahme von Hand gestartet.':
        '已手动开始录制。',
    'Aufnahme wird beendet …':
        '正在停止录制…',
    'Aufnahme-Laufwerk fast voll – Aufnahme beendet':
        '录像驱动器几乎已满，录制已停止',
    'Aufnahme-Laufwerk fast voll – nichts gestartet':
        '录像驱动器几乎已满，未开始录制',
    'Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet':
        '录像驱动器未连接，未开始录制',
    'Aufnahmen sind aus.':
        '录像已关闭。',
    'Ausgewogen':
        '均衡',
    'Automatisch':
        '自动',
    'Bereit':
        '就绪',
    'Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert.':
        '片段的画面高度，小于录像时会缩小，绝不会放大。',
    'CPU (x264/x265)':
        'CPU（x264/x265）',
    'Clip speichern (F8)':
        '保存片段（F8）',
    "Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s – in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.":
        '即时片段（F8）设置为 {clip} 秒，但 OBS 的回放缓存只保存 {buf} 秒。在 OBS 中：设置 → 输出 → 回放缓存 → 最长回放时间。',
    'Die Datei erscheint im Tab Aufnahmen':
        '文件会显示在“录像”选项卡中',
    'Es läuft schon eine Aufnahme':
        '已有录制正在进行',
    'H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel kleiner, braucht aber einen neueren Player.':
        'H.264 到处都能播放；HEVC（H.265）在相同画质下约小三分之一，但需要较新的播放器。',
    'Hoch':
        '高',
    'Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen.':
        '未选择录像文件夹 – 设置 → 录像。',
    'Keine Aufnahme':
        '无录像',
    'Keine Aufnahme läuft':
        '没有正在进行的录制',
    'Keine Aufnahme läuft.':
        '没有正在进行的录制。',
    'Kodiere {file} … ({how}, dauert etwas)':
        '正在编码 {file}…（{how}，需要一点时间）',
    'Kodierung':
        '编码',
    'Marke setzen':
        '设置标记',
    'Nimmt auf':
        '正在录制',
    'Nimmt auf (von Hand gestartet)':
        '正在录制（手动开始）',
    'Nimmt die Runde in der laufenden Aufnahme auf':
        '在正在进行的录制中录制对局',
    'OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder Auflösung senken.':
        'OBS 正在跳帧（{total} 帧中 {n} 帧，编码器过载），请在 OBS 中降低预设或分辨率。',
    'OBS nicht erreichbar':
        '无法连接 OBS',
    'OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → Verbindungen → OBS → Verbindung testen). {why}':
        '请启动 OBS，启用其 WebSocket 服务器，检查端口/密码（设置 → 连接 → OBS → 测试连接）。{why}',
    'OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).':
        'OBS 渲染时丢帧（{total} 帧中 {n} 帧，显卡繁忙）。',
    'Pause':
        '暂停',
    'Pausiert':
        '已暂停',
    'Schnell':
        '快速',
    'Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. Hoch: grösser, nahe am Original.':
        '快速：更小更快，明显更模糊。均衡：与以前相同。高：更大，接近原画质。',
    'Stoppen mit demselben Hotkey oder im Tab Aufnahmen':
        '用同一快捷键或在“录像”选项卡中停止',
    'Warte auf OBS …':
        '正在等待 OBS…',
    'Wie aufgenommen':
        '与录制时相同',
    'Wiederholungspuffer aus':
        '回放缓存已关闭',
    'Wiederholungspuffer in OBS nicht aktiviert':
        'OBS 中未启用回放缓存',
    'Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; „Automatisch“ nimmt die erste, die geht.':
        '由什么编码片段：显卡（NVENC、AMF、Quick Sync，仅当 ffmpeg 在此确实能使用时）几乎不占用处理器；“自动”会选择第一个可用的。',
    'letzter Clip {file} (vor {age})':
        '上一个片段 {file}（{age}前）',
    'Fortsetzen':
        '继续',
    'von Hand gestartet':
        '手动开始',
    'von OBS selbst gestartet':
        '在 OBS 中开始',
    'Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den Aufnahmeordner.':
        '立即停止正在进行的录制（对局没有尾段），并将其归档到录像文件夹。',
    'Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken bleiben an ihrer Stelle.':
        '暂停正在进行的录制；“继续”会在同一文件中继续录制。标记保持原位。',
    'Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. Ohne Sofort-Clip.':
        '在正在进行的录制中记下此刻（⚑），片段编辑器之后会跳到这里。不生成即时片段。',
    'Setzt die pausierte Aufnahme fort.':
        '继续已暂停的录制。',
    'Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.':
        '立即手动开始录制，在对局之外也可以。它会一直运行，直到你停止它或 DBD 关闭；地图横幅会为它命名。快捷键可配置。',
    'Wie F8: speichert die letzten Sekunden als Sofort-Clip (Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.':
        '与 F8 相同：将最后几秒保存为即时片段（时长在“设置 → 录像”中设置），如果有录制正在进行，还会设置一个标记。',
    '1 Eintrag':
        '1 个条目',
    '{n} Einträge':
        '{n} 个条目',
    '5 Sekunden vor (Shift+→).':
        '前进 5 秒（Shift+→）。',
    '5 Sekunden zurück (Shift+←).':
        '后退 5 秒（Shift+←）。',
    'Auf der Zeitleiste öffnen':
        '在时间轴上打开',
    'Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s':
        '录像 {start} – {end} · 在时间轴上从 {at} 起 · {length} 秒',
    'Bibliothek':
        '媒体库',
    'Bibliothek ein-/ausblenden.':
        '显示/隐藏媒体库。',
    'Clip entfernt – die Aufnahme bleibt, wie sie ist.':
        '片段已移除，录像保持不变。',
    'Clip geteilt – jetzt {n} Clips.':
        '片段已分割，现在共 {n} 个片段。',
    'Clip {n} von {total}':
        '片段 {n}/{total}',
    'Den ganzen Schnitt einpassen (Strg+0).':
        '适应整个剪辑（Ctrl+0）。',
    'Der Clip unter dem Abspielkopf beginnt hier (Taste I).':
        '播放头下的片段从这里开始（按键 I）。',
    'Der Clip unter dem Abspielkopf endet hier (Taste O).':
        '播放头下的片段在这里结束（按键 O）。',
    'Diese Aufnahme ist schon auf der Zeitleiste.':
        '此录像已在时间轴上。',
    'Ein Bild vor (Strg+→); → eine Sekunde.':
        '前进一帧（Ctrl+→）；→ 前进一秒。',
    'Ein Bild zurück (Strg+←); ← eine Sekunde.':
        '后退一帧（Ctrl+←）；← 后退一秒。',
    'Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt.':
        '从时间轴上移除标记的片段（Del），录像保留。',
    'Exportieren':
        '导出',
    'Fog Scout · Editor':
        'Fog Scout · 编辑器',
    'Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze.':
        '此处无法分割：播放头位于片段边缘。',
    'Hier teilen':
        '在此分割',
    'Inspector ein-/ausblenden.':
        '显示/隐藏检查器。',
    'Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        '没有录像：OBS 录像和片段会显示在这里，“导入”可导入其他视频文件。',
    'Keine Clips auf der Zeitleiste.':
        '时间轴上没有片段。',
    'Kürzeste zuerst':
        '最短的在前',
    'Lautstärke der Vorschau (nicht des Clips).':
        '预览的音量（不是片段的音量）。',
    '? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export':
        '? 所有快捷键 · Space 播放 · ←/→ 1 秒 · Shift 5 秒 · Ctrl 或 ,/. 1 帧 · ↑/↓ 剪辑点 · I/O 片段从此处开始/结束 · S 分割 · Del 删除 · Ctrl+Z/Y 撤销/重做 · F 全屏 · Ctrl+S 项目 · Ctrl+E 导出',
    'Längste zuerst':
        '最长的在前',
    'Löschen':
        '删除',
    'Name A–Z':
        '名称 A–Z',
    'Name des Projekts – auch der Name des exportierten Clips.':
        '项目名称，也是导出片段的名称。',
    'Neueste zuerst':
        '最新的在前',
    'Pause (Leertaste)':
        '暂停（Space）',
    'Projekt':
        '项目',
    'Projekt geladen: {name}':
        '项目已加载：{name}',
    'Projekt gespeichert: {file}':
        '项目已保存：{file}',
    'Rückgängig (Strg+Z).':
        '撤销（Ctrl+Z）。',
    'Rückgängig.':
        '已撤销。',
    'Sichtbar':
        '可见',
    'Sortierung der Bibliothek.':
        '媒体库的排序。',
    'Spielt den ganzen Schnitt von vorn ab und springt danach zurück.':
        '从头播放整个剪辑，之后跳回。',
    'Standbild am Abspielkopf als PNG neben den Clips speichern.':
        '在播放头处将静帧保存为 PNG，放在片段旁边。',
    'Stärke':
        '粗细',
    'Teilen':
        '分割',
    'Teilt den Clip unter dem Abspielkopf in zwei (Taste S).':
        '将播放头下的片段一分为二（按键 S）。',
    'Ton der Vorschau an/aus (Windows).':
        '预览声音开/关（Windows）。',
    'Videodatei importieren':
        '导入视频文件',
    'Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie eine Aufnahme öffnen.':
        '导入一个视频文件，它会出现在媒体库中，并能像录像一样打开。',
    'Videos':
        '视频',
    'Vollbild – nur die Vorschau (F, Esc beendet).':
        '全屏，只显示查看器（F，Esc 退出）。',
    'Wiederholen (Strg+Y).':
        '重做（Ctrl+Y）。',
    'Wiederholt.':
        '已重做。',
    'Zeitleiste':
        '时间轴',
    'Zeitleiste ein-/ausblenden.':
        '显示/隐藏时间轴。',
    'Zeitleiste einpassen':
        '适应时间轴',
    'Zeitleiste herauszoomen (−, Strg+Mausrad).':
        '缩小时间轴（−，Ctrl+滚轮）。',
    'Zeitleiste hineinzoomen (+, Strg+Mausrad).':
        '放大时间轴（+，Ctrl+滚轮）。',
    'Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit.':
        '为标记的片段设置慢动作或快进。声音随之变化。',
    'Zum Anfang (Pos1).':
        '到开头（Home）。',
    'Zum Ende (Ende).':
        '到结尾（End）。',
    '{at} liegt in keinem Clip der Zeitleiste.':
        '{at} 不在时间轴的任何片段中。',
    '{n} Clip(s) · {length} s':
        '{n} 个片段 · {length} 秒',
    'Älteste zuerst':
        '最早的在前',
    'Öffnen aus der Bibliothek ist hier nicht verfügbar.':
        '此处无法从媒体库打开。',
    'Fehler in {step} – siehe Log.':
        '{step} 出错，详见日志。',
    'Strg+{n}':
        'Ctrl+{n}',
    'Tastenkürzel':
        '键盘快捷键',
    'Schliessen (? oder Esc)':
        '关闭（? 或 Esc）',
    'Wiedergabe':
        '播放',
    'Werkzeuge':
        '工具',
    'Leertaste':
        '空格',
    'Abspielen / Anhalten':
        '播放/暂停',
    '1 Sekunde zurück / vor':
        '后退/前进 1 秒',
    'Shift+← / →':
        'Shift+← / →',
    '5 Sekunden zurück / vor':
        '后退/前进 5 秒',
    'Strg+← / →  ·  , / .':
        'Ctrl+← / →  ·  , / .',
    '1 Bild zurück / vor':
        '后退/前进 1 帧',
    'Pos1 / Ende':
        'Home / End',
    'Zum Anfang / zum Schluss':
        '到开头/到结尾',
    'Zur nächsten Marke':
        '到下一个标记',
    'Untertitel {a}–{b}.':
        '字幕 {a}–{b}。',
    '{file} wartet – {n} Export(e) davor.':
        '{file} 正在等待，前面还有 {n} 个导出。',
    'Kodiere {file} …':
        '正在编码 {file}…',
    'Titel & Vorschaubild':
        '标题和缩略图',
    '{ki} fragt: {question}':
        '{ki} 提问：{question}',
    'Deine Antwort …':
        '你的回答…',
    'Name der Vorlage':
        '模板名称',
    'Als Vorlage speichern':
        '另存为模板',
    'Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen.':
        '将你刚才执行的步骤（不含打码框）保存为模板，时间从开头或结尾算起，因此也适用于其他时长。',
    'Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, kostenlos; erst „Übernehmen“ ändert den Schnitt.':
        '为此剪辑建议模板中的步骤，不使用 {ki}，免费；只有“应用”才会更改剪辑。',
    'Vorlage löschen':
        '删除模板',
    'Entfernt die gewählte Vorlage.':
        '移除所选模板。',
    'Bitte einen Namen für die Vorlage eingeben.':
        '请为模板输入名称。',
    'Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu).':
        '没有可作为模板的内容（打码框不属于模板）。',
    'Vorlage „{name}“ gespeichert.':
        '模板“{name}”已保存。',
    'Vorlage „{name}“':
        '模板“{name}”',
    'Vorlage „{name}“ gelöscht.':
        '模板“{name}”已删除。',
    'Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts wird hochgeladen.':
        '将与“检查导出”相同的八张静帧发送给 {ki}；{ki} 选出最佳缩略图并建议一个标题。标题由你自己采用，缩略图只作为图片保存在“Clips”中，不会上传任何内容。',
    '{ki} sucht unter {n} Standbildern ein Vorschaubild …':
        '{ki} 正在从 {n} 张静帧中挑选缩略图…',
    'Als Short-Titel: „{title}“':
        '作为短视频标题：“{title}”',
    'Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für YouTube kopierst du ihn selbst.':
        '将该标题用作短视频标题（一个撤销步骤）。用于 YouTube 时请自行复制。',
    'Vorschaubild bei {at} speichern':
        '保存 {at} 处的缩略图',
    'Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im Export, mit dem Titel. Hochgeladen wird nichts.':
        '将此静帧以完整尺寸保存为 PNG 到“Clips”中，按导出时的方式打码，并带标题。不会上传任何内容。',
    'Short-Titel übernommen.':
        '已采用短视频标题。',
    'Vorschaubild':
        '缩略图',
    'Export prüfen':
        '检查导出',
    'Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf einen Fund springt hin und schlägt einen Zensurkasten vor.':
        '将完成剪辑的八张静帧（按导出方式裁剪，打码区域已打码）发送给 {ki}；{ki} 会报告仍可辨认的名称或聊天，以及其他不应以这种方式分享的内容。单击某项发现会跳到该处并建议一个打码框。',
    '{ki} prüft {n} Standbilder des fertigen Schnitts …':
        '{ki} 正在检查完成剪辑的 {n} 张静帧…',
    '{n} von {m} Standbildern geprüft.':
        '已检查 {m} 张静帧中的 {n} 张。',
    '{ki} hat nichts gefunden, das so nicht geteilt werden sollte.':
        '{ki} 没有发现不应以这种方式分享的内容。',
    'Springt hin und schlägt einen Zensurkasten für diese Stelle vor.':
        '跳到该处并为此位置建议一个打码框。',
    'Springt hin.':
        '跳到该处。',
    'Vorschlag bei {at} – „Übernehmen“ verdeckt die Stelle.':
        '{at} 处的建议，“应用”会遮盖该位置。',
    'Name lesbar':
        '名称可辨认',
    'Chat lesbar':
        '聊天可辨认',
    'Auffällig':
        '引人注意',
    'Text finden':
        '查找文字',
    'Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert.':
        '在播放头处的画面中查找文字（名称、聊天），在这台电脑上进行，不发送任何内容。找到的内容会编号显示。',
    'Vorschläge übernehmen':
        '采用建议',
    'Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum Rückgängigmachen).':
        '将编号的发现转为打码框（一个撤销步骤）。',
    'Vorschläge verwerfen':
        '放弃建议',
    '{ki}: nur Namen':
        '{ki}：只要名称',
    'Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die Namen oder Chat zeigen – die übrigen Vorschläge fallen weg.':
        '将静帧（打码区域保持打码）连同编号的发现发送给 {ki}；{ki} 只指出显示名称或聊天的编号，其他建议将被移除。',
    'Die Texterkennung ist in dieser Installation nicht vorhanden.':
        '此安装中没有文字检测功能。',
    'Suche Text im Bild …':
        '正在画面中查找文字…',
    'Das Bild liess sich nicht nach Text durchsuchen.':
        '无法在画面中搜索文字。',
    'Kein Text gefunden, der nicht schon verdeckt ist.':
        '没有找到尚未遮盖的文字。',
    '{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.':
        '找到 {n} 处文字，“应用”会将其遮盖。',
    '{n} Kästen gesetzt.':
        '已设置 {n} 个框。',
    '{ki} sieht sich {n} Fundstellen an …':
        '{ki} 正在查看 {n} 处发现…',
    '{ki} hält keine Fundstelle für einen Namen oder Chat.':
        '{ki} 认为这些发现中没有名称或聊天。',
    '{n} Fundstellen zeigen laut {ki} Namen oder Chat.':
        '{ki} 说有 {n} 处发现显示名称或聊天。',
    'Kasten ab hier':
        '框从此处开始',
    'Kasten bis hier':
        '框到此处为止',
    'Kasten immer':
        '框始终有效',
    'Gilt ab hier':
        '从此处起有效',
    'Gilt bis hier':
        '到此处为止有效',
    'Gilt immer':
        '始终有效',
    'Datei …':
        '文件 …',
    'Wie unter „Format und Qualität“ eingestellt: {format}':
        '按“格式和质量”中的设置：{format}',
    'zu lang (höchstens {limit} min)':
        '太长（最多 {limit} 分钟）',
    'Schnell teilen':
        '快速分享',
    'Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor.':
        '遮住名称、选择声音，并直接在这里导出所选范围，无需打开大编辑器。',
    'Namen zensieren':
        '遮住名称',
    'Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.':
        '遮住片段中的框。如果还没有框，会在左下角的幸存者名称上放一个。在画面中：拖动可移动，拖动边框可调整大小，Del 键可删除。',
    'Aus = der Clip hat keinen Ton.':
        '关闭 = 片段没有声音。',
    '„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads.':
        '“遮住名称”已开启，但此片段中没有框。未导出任何内容。“不遮住直接导出”会将其关闭，对 YouTube 上传也生效。',
    'Kasten auf die Namen setzen':
        '在名称上放一个框',
    'Ohne Zensur exportieren':
        '不遮住直接导出',
    'Ton beim Abspielen':
        '播放时的声音',
    'Ton der Aufnahme':
        '录像的声音',
    'Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) werden danach hochgeladen. Exporte für Discord und GIFs nicht.':
        'YouTube 上传已开启：为 YouTube 导出的、作为 Short 导出的或作为文件（“快速”、“精确”）导出的片段随后会被上传。为 Discord 导出的和 GIF 不会。',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.':
        '片段用于什么？所选用途决定格式和大小。',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts.':
        '片段用于什么？所选用途决定格式和大小。程序不会发送任何内容。',
    'Exportieren wie zuletzt':
        '按上次方式导出',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen.':
        '这个片段用来做什么？所选项决定格式和大小。Ctrl+E 使用上次的选择。片段保存在录像旁的“Clips”文件夹中。',
    'Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem Format, das hier eingestellt ist.':
        '将剪辑写成片段，保存到录像旁的“Clips”文件夹，使用此处设置的格式。',
    'Kodiere {file} … {n} %':
        '正在编码 {file} … {n}%',
    'Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.':
        '已复制：{file}（{mb} MB），在聊天中按 Ctrl+V 粘贴。剪贴板内容已被覆盖。',
    'Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.':
        '已保存：{file}（{mb} MB），未复制，剪贴板正被占用。',
    'geteilt':
        '已分享',
    'Geteilte ausblenden':
        '隐藏已分享',
    'An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das Schild „geteilt“ und bleiben im Ordner „Clips“.':
        '开启：列表中不显示编辑器为 Discord 导出的片段。它们带有“已分享”标签，文件仍保留在“Clips”文件夹中。',
    'vom letzten Mal':
        '沿用上次',
    "Nur in diesem Clip löschen": "仅在此片段中删除",
    "Entfernen, auch für die nächsten Clips.": "移除，之后的片段也不再出现。",
    'Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. Einmal verschoben gilt er für jedes Bildformat.':
        '有一个记住的框来自旧版本，请检查它在这里的位置是否正确。移动一次后，它就适用于所有画面比例。',
    'Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da.':
        '仅在此片段中移除了该框，下一个片段中仍会出现。',
    "Kasten entfernt, auch für die nächsten Clips.": "已移除该框，之后的片段也不再出现。",
    'Art (alle Kästen)':
        '样式（所有框）',
    'Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein Name erst später erscheint.':
        '标记的框只从播放头处的画面起生效，例如某个名称较晚才出现时。',
    'Der markierte Kasten gilt nur bis zum Bild am Abspielkopf.':
        '标记的框只到播放头处的画面为止有效。',
    'Der markierte Kasten gilt wieder für die ganze Aufnahme.':
        '标记的框重新对整个录像生效。',
    'Kasten {n} gilt von {a} bis {b} der Aufnahme.':
        '框 {n} 在录像的 {a} 到 {b} 之间生效。',
    'Kasten {n} gilt für die ganze Aufnahme.':
        '框 {n} 对整个录像生效。',
    'Am Anfang der Aufnahme gibt es kein „bis hier“.':
        '录像开头处没有“到此处为止”。',
    '{n} davon nur zeitweise.':
        '其中 {n} 个只在一段时间内有效。',
    'Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4':
        '后退/停止/播放，再按 L：×2、×4',
    'Vollbild an / aus':
        '全屏开/关',
    'Clip beginnt / endet am Abspielkopf':
        '片段在播放头处开始/结束',
    'S oder Strg+B':
        'S 或 Ctrl+B',
    'Clip am Abspielkopf teilen':
        '在播放头处分割片段',
    'Entf':
        'Del',
    "Markierten Clip oder Bereich löschen": "删除选中的片段或区间",
    'Hinein- / herauszoomen':
        '放大/缩小',
    'Strg+0':
        'Ctrl+0',
    'Ganze Zeitleiste zeigen':
        '显示整个时间轴',
    'Auswählen':
        '选择',
    'Bildausschnitt':
        '裁剪',
    'Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie':
        '取消、退出工具或清除选择，绝不会关闭',
    'Strg+W':
        'Ctrl+W',
    'Editor schliessen':
        '关闭编辑器',
    'Abgebrochen.':
        '已取消。',
    'Esc schliesst den Editor nicht – schliessen mit × oder Strg+W.':
        'Esc 不会关闭编辑器，请用 × 或 Ctrl+W 关闭。',
    'Strg+Z / Strg+Y':
        'Ctrl+Z / Ctrl+Y',
    'Rückgängig / Wiederholen':
        '撤销/重做',
    'Strg+S':
        'Ctrl+S',
    'Projekt speichern':
        '保存项目',
    'Strg+E':
        'Ctrl+E',
    'Diese Übersicht ein / aus':
        '此概览开/关',
    'In der Statistik zeigen':
        '在统计中显示',
    'Aufnahme dieser Runde öffnen':
        '打开此对局的录像',
    'Runde markieren: Rolle, Farming, Killer oder Map korrigieren, löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme.':
        '标记一局：更正角色、刷分、杀手或地图，删除，或右键单击。双击显示录像。',
    'OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben.':
        '在这台电脑/用户账户上无法读取 OBS 密码，请重新输入。',
    'Als neues Projekt speichern':
        '另存为新项目',
    'Autosave aus':
        '自动保存已关闭',
    'Bereich übernehmen':
        '采用该范围',
    'Bereich übernommen – Strg+Z stellt das Projekt wieder her.':
        '已采用该范围，Ctrl+Z 可恢复项目。',
    'Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. Deine Fassung liegt unter Sicherungen und lokal.':
        '项目在 Fog Scout 之外被更改或存在两份。你的版本保存在 Sicherungen 下以及本地。',
    'Die Aufnahme konnte nicht geprüft werden.':
        '无法检查录像。',
    'Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz herunterladen.':
        '录像只在云端，检查它需要下载整个文件。',
    'Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt ist anders). Es wurde nicht geladen.':
        '录像与已保存的项目不匹配（内容不同），未加载。',
    'Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt.':
        '项目的片段无法读取，显示默认片段。',
    'Die Projektdatei ist unlesbar und wurde nicht geladen.':
        '项目文件无法读取，未加载。',
    'Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist lokal gesichert.':
        '项目文件在 Fog Scout 之外被删除或移动。你的状态保存在本地。',
    'Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.':
        '项目文件已被重命名。你的状态保存在本地。',
    'Dieses Projekt ist schon in einem anderen Fenster offen – hier wird nichts gespeichert.':
        '此项目已在另一个窗口中打开，此处不会保存任何内容。',
    'Editor-Projekte automatisch speichern':
        '自动保存编辑器项目',
    'Editor-Projekte nicht gesichert':
        '编辑器项目未安全保存',
    'Editor-Projekte werden noch gesichert …':
        '编辑器项目仍在安全保存中…',
    'Editor: automatisches Speichern an.':
        '编辑器：自动保存已开启。',
    'Editor: automatisches Speichern aus – Strg+S speichert das Projekt.':
        '编辑器：自动保存已关闭，按 Ctrl+S 保存项目。',
    'Eine wählen …':
        '选择一个…',
    'Erneut prüfen':
        '重新检查',
    'Es gibt ein Projekt zu einer gleichnamigen, aber veränderten Aufnahme.':
        '存在一个用于同名录像的项目，但该录像已更改。',
    "In diesem Bild ist kein Kasten zu sehen.": "此画面中看不到任何框。",
    "Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt ihn.": "此剪辑已被编辑（{n} 个片段）。采用预览中的范围（{a}–{b}）将替换它。",
    "Schnitt behalten": "保留剪辑",
    'Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt seine Clips.':
        '此录像有一个已保存的项目（{n} 个片段）。采用预览中的范围（{a}–{b}）将替换其片段。',
    'Gespeichertes Projekt gefunden – die Aufnahme wird geprüft.':
        '找到已保存的项目，正在检查录像。',
    'Kein Projekt':
        '无项目',
    'Kein Projekt – Strg+S legt ein neues an.':
        '无项目，按 Ctrl+S 新建一个。',
    'Keine öffnen':
        '都不打开',
    'Laden':
        '加载',
    'Lokal gesicherter Stand eines fehlenden Projekts gefunden.':
        '找到一个缺失项目在本地保存的状态。',
    'Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen gehen dann verloren.':
        '至少有一个编辑器状态既不在其项目中，也未保存在本地（保存卡住或无法访问文件夹）。仍然退出吗？未安全保存的更改将会丢失。',
    'Neu beginnen':
        '新建',
    'Neuerer Stand aus der lokalen Rettungskopie geladen.':
        '已从本地救援副本加载较新的状态。',
    'Neues Projekt':
        '新项目',
    'Nicht laden':
        '不加载',
    'Nicht schliessen':
        '不关闭',
    'Nicht wiederherstellen':
        '不恢复',
    'Nichts tun':
        '什么也不做',
    'Ohne Prüfung laden':
        '不检查直接加载',
    'Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, gleiche Grösse).':
        '找到 Fog Scout 1.17 或更早版本的项目（名称相同，大小相同）。',
    'Projekt aus neuerer Version – wird nicht überschrieben':
        '来自较新版本的项目，未覆盖',
    'Projekt behalten':
        '保留项目',
    'Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen.':
        '项目已打开，未采用预览中的范围。',
    'Projekt nicht gespeichert und keine Rettungskopie möglich: {why}':
        '项目未保存，且无法创建救援副本：{why}',
    'Projekt wiederherstellen':
        '恢复项目',
    'Projekt wird gespeichert …':
        '正在保存项目…',
    'Projekt wird gesucht …':
        '正在查找项目…',
    'Prüfen':
        '检查',
    'Prüft Aufnahme …':
        '正在检查录像…',
    'Prüft Aufnahme … {p} %':
        '正在检查录像… {p} %',
    'Speichern und schliessen':
        '保存并关闭',
    'Trotzdem laden':
        '仍然加载',
    'Trotzdem schliessen':
        '仍然关闭',
    'Ungespeicherte Änderungen von {when} gefunden.':
        '发现 {when} 的未保存更改。',
    'Ungespeicherte Änderungen.':
        '未保存的更改。',
    'Update wartet: Editor-Projekte werden gesichert …':
        '更新正在等待：编辑器项目正在安全保存…',
    'Verwerfen und schliessen':
        '放弃并关闭',
    'Wiederherstellen':
        '恢复',
    'Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die ganze Aufnahme ist, kann Fog Scout nicht bestätigen.':
        '此录像有一个从未完整检查过的项目。开始、结束和大小都匹配；但 Fog Scout 无法确认它是否是完整的录像。',
    'Zuordnung nicht geprüft':
        '关联未检查',
    '{n} Projektdateien passen zu dieser Aufnahme – keine wurde geöffnet.':
        '有 {n} 个项目文件与此录像匹配，未打开任何一个。',
    '● Änderungen':
        '● 有更改',
    '⚠ Mehrere Projektdateien – Auswahl nötig':
        '⚠ 有多个项目文件，请选择一个',
    '⚠ Nicht gespeichert – {why}':
        '⚠ 未保存 – {why}',
    '⚠ Nicht im Projekt gespeichert – lokal gesichert':
        '⚠ 未保存在项目中，已保存在本地',
    '⚠ Projekt ausserhalb geändert':
        '⚠ 项目在外部被更改',
    '⚠ Projektdatei fehlt – Änderungen nur lokal gesichert':
        '⚠ 项目文件缺失，更改仅保存在本地',
    '⚠ Speichern hängt':
        '⚠ 保存卡住',
    '✓ Gespeichert {at}':
        '✓ 已于 {at} 保存',
    'Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S schreibt das Projekt; dazwischen hält der Editor einen lokalen Wiederherstellungsstand.':
        '大编辑器会自动保存其项目（更改后 1.5 秒，拖动时绝不保存），并带有备份和本地副本，以防项目文件无法写入。关闭：只有 Ctrl+S 会写入项目；在此期间编辑器会保留一个本地恢复状态。',
    'Auf alle Clips':
        '应用到所有片段',
    'Bild bei {at} der Aufnahme · {length} s ohne Ton':
        '录像 {at} 处的画面 · {length} 秒，无声音',
    'Den Ausschnitt am Anfang des Clips in der Vorschau ziehen – dazwischen fährt die Kamera gleichmässig.':
        '在预览中拖动片段开始处的画框，期间镜头会匀速移动。',
    'Den Ausschnitt am Ende des Clips in der Vorschau ziehen.':
        '在预览中拖动片段结束处的画框。',
    'Der Clip zeigt wieder das ganze Bild.':
        '片段重新显示整个画面。',
    'Effekte entfernen':
        '移除效果',
    'Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start.':
        '固定画框：开始和结束相同，结束画框跟随开始画框。',
    'End-Ausschnitt':
        '结束画框',
    'Farbe auf alle {n} Clips übernommen.':
        '颜色已应用到全部 {n} 个片段。',
    'Heller oder dunkler – nur dieser Clip.':
        '更亮或更暗，仅此片段。',
    'Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen.':
        '将此片段的亮度、对比度和饱和度恢复为录制时的状态。',
    'Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton.':
        '将播放头处的画面保持设定的时长（按键 P），无声音。',
    'Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.':
        '颜色更浓或更淡，最左边为黑白，仅此片段。',
    'Mehr oder weniger Kontrast – nur dieser Clip.':
        '对比度更高或更低，仅此片段。',
    'Ohne Bewegung':
        '不移动',
    'Rückwärts':
        '倒放',
    'Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.':
        '倒放每个片段最多 {n} 秒，请先分割此片段。',
    'Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens {n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).':
        '倒放片段，声音也一样。此录像每个片段最多 {n} 秒（否则 ffmpeg 需要的内存太多）。',
    'Standbild am Abspielkopf einfügen':
        '在播放头处插入静帧',
    'Standbild einfügen':
        '插入静帧',
    'Standbild eingefügt: {n} s ohne Ton.':
        '已插入静帧：{n} 秒，无声音。',
    'Standbild hier einfügen':
        '在此插入静帧',
    'Standbild – Clip {n} von {total}':
        '静帧 – 片段 {n}/{total}',
    'Start-Ausschnitt':
        '开始画框',
    'Wie lange ein Standbild steht – für ein neues, oder für das markierte Standbild.':
        '静帧保持多长时间，适用于新静帧或标记的静帧。',
    'Zoom':
        '缩放',
    'Zoom entfernen':
        '移除缩放',
    'Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – Esc beendet.':
        '缩放：在预览中拖动画框，或拖动其角放大/缩小，Esc 结束。',
    '{n}  Standbild {length} s':
        '{n}  静帧 {length} 秒',
    'Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig).':
        '将此片段的亮度、对比度和饱和度应用到时间轴上的所有片段（一步，Ctrl+Z 可撤销）。',
    'Als Short anzeigen':
        '以短视频显示',
    'Beginnt hier':
        '从这里开始',
    'Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.':
        '文字从播放头起在短视频底部显示 {n} 秒。',
    'Der markierte Untertitel beginnt am Abspielkopf.':
        '标记的字幕从播放头处开始。',
    'Der markierte Untertitel endet am Abspielkopf.':
        '标记的字幕在播放头处结束。',
    'Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen.':
        '预览显示带标题和字幕的完成竖屏视频，绘图和打码在导出中生效，此处不显示。',
    'Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen.':
        '此剪辑的片段、绘图或字幕太多，无法一次导出，请分成两次导出。',
    'Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.':
        '短视频最长 {limit} 分钟，此剪辑为 {seconds} 秒，请剪短。',
    'Endet hier':
        '在这里结束',
    'Entfernen':
        '移除',
    'Entfernt den markierten Untertitel.':
        '移除标记的字幕。',
    'Erst den Text des Untertitels eingeben.':
        '请先输入字幕文字。',
    'Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min':
        '竖屏 1080×1920，用于 YouTube Shorts 和 TikTok，最长 3 分钟',
    'Schriftgrösse des Titels.':
        '标题的字号。',
    'Short / TikTok (9:16)':
        '短视频 / TikTok（9:16）',
    'Short 1080×1920, {fps} fps':
        '短视频 1080×1920，{fps} fps',
    'Text eingeben, dann „Untertitel am Abspielkopf“':
        '输入文字，然后点击“在播放头处添加字幕”',
    'Titel':
        '标题',
    'Titel oben (leer = keiner)':
        '顶部标题（留空 = 无）',
    'Unscharfer Hintergrund':
        '模糊背景',
    'Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der 9:16-Ausschnitt unter Bild) füllt das Hochformat.':
        '模糊背景：整个游戏画面位于中间，上下是同一画面的模糊版本。裁剪：中间部分（或“画面”下的 9:16 裁剪）填满竖屏画框。',
    'Untertitel':
        '字幕',
    'Untertitel am Abspielkopf':
        '在播放头处添加字幕',
    'Zuschnitt 9:16':
        '裁剪 9:16',
    'gross':
        '大',
    'klein':
        '小',
    'mittel':
        '中',
    '⚠ länger als {n} min – so nicht exportierbar':
        '⚠ 超过 {n} 分钟，无法这样导出',
    '(Datei fehlt – wird nicht exportiert)':
        '（文件缺失，未导出）',
    'Beginnt am Abspielkopf':
        '从播放头处开始',
    'Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt ihn am meisten. Aus: beide gleich laut wie eingestellt.':
        '播放音乐时游戏声音会自动变小，“强”降低得最多。关闭：两者都按设定的音量。',
    'Der markierte Ton-Clip beginnt am Abspielkopf.':
        '所选音频片段从播放头处开始。',
    'Die Musik wird am Anfang des Clips lauter.':
        '音乐在片段开头淡入。',
    'Die Musik wird zum Ende des Clips leiser.':
        '音乐在片段结尾淡出。',
    'Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im Export läuft die Musik weiter.':
        '预览中也会播放音乐；静帧在预览中无声，导出时音乐会继续播放。',
    'Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die Spur A2 legen – oder die Datei direkt auf A2 ziehen.':
        '将你自己的音频或视频文件（音乐、解说）放到播放头处的 A2 音轨上，或将文件拖到 A2 上。',
    'Höchstens {n} Ton-Clips.':
        '最多 {n} 个音频片段。',
    'Kein Ton in {file}.':
        '{file} 中没有声音。',
    'Keine Ton- oder Videodatei: {file}':
        '不是音频或视频文件：{file}',
    'Lautstärke':
        '音量',
    'Lautstärke der ganzen Spur A2.':
        '整个 A2 音轨的音量。',
    'Lautstärke des Spieltons im fertigen Clip.':
        '完成的片段中游戏声音的音量。',
    'Lautstärke nur dieses Ton-Clips.':
        '仅此音频片段的音量。',
    'Lese {file} …':
        '正在读取 {file}…',
    'Musik aus':
        '音乐淡出',
    'Musik ein':
        '音乐淡入',
    'Musik hinzufügen':
        '添加音乐',
    'Musik hinzufügen …':
        '添加音乐…',
    'Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“':
        '将音乐或解说拖到这里，或右键单击“添加音乐…”',
    'Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt.':
        '将所选音频片段从 A2 音轨上移除，文件保留。',
    'Noch keine Musik – Spielton wie aufgenommen.':
        '还没有音乐，游戏声音保持录制时的样子。',
    'Spielton':
        '游戏声音',
    'Spielton unter Musik':
        '音乐下的游戏声音',
    'Ton und Video':
        '音频和视频',
    'Ton-Clip entfernen':
        '移除音频片段',
    'Ton-Clip {file} entfernt – die Datei bleibt.':
        '已移除音频片段 {file}，文件保留。',
    'leicht':
        '轻',
    'stark':
        '强',
    '{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.':
        '{file} 从 {at} 起位于 A2 上，其下的游戏声音会变小。',
    '{file}: {start} – {end} der Datei, im Clip ab {at}':
        '{file}：文件的 {start} – {end}，在片段中从 {at} 起',
    '{n} Ton-Clip(s) auf A2.':
        'A2 上有 {n} 个音频片段。',
    'Als Montage öffnen …':
        '作为合集打开…',
    "Anderes Bildformat: Die Zensur-Kästen verdecken hier je zwei Stellen, die der ersten Aufnahme und die umgerechnete – bitte prüfen.":
        "画面比例不同：每个打码框在此处遮住两个位置，即第一段录像中的位置和换算后的位置 – 请检查。",
    'Andere Grösse ({w}×{h}) – im Export mit schwarzen Rändern eingepasst.':
        '尺寸不同（{w}×{h}），导出时会加黑边适配。',
    'Aufnahme fehlt oder ist nicht lesbar: {file}':
        '录像缺失或无法读取：{file}',
    'Eine Montage übernimmt keinen Bereich aus der Vorschau.':
        '合集不会采用预览中的范围。',
    'Erst wenn das Projekt geladen ist.':
        '仅在项目加载后。',
    'Für eine Montage mindestens zwei Videos markieren.':
        '合集至少需要选择两个视频。',
    'Höchstens {n} Aufnahmen in einer Montage.':
        '一个合集最多 {n} 个录像。',
    'Jetzt eine Montage – sie wird unter Clips → Montagen gespeichert. Das Projekt der Runde bleibt, wie es zuletzt gespeichert war.':
        '现在是合集，它保存在 Clips → Montagen 下。该对局的项目保持上次保存时的状态。',
    'Montage aus {n} Aufnahmen':
        '{n} 个录像的合集',
    'Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}':
        '无法打开合集，其第一个录像缺失：{file}',
    'Montage {date}':
        '合集 {date}',
    'Nicht gefunden: {files} – ihre Clips sind rot, Exportieren geht erst, wenn sie entfernt sind.':
        '未找到：{files}，它们的片段显示为红色；移除后即可导出。',
    'Nur lesen':
        '只读',
    'Trotzdem verwenden':
        '仍然使用',
    'Video nicht lesbar: {file}':
        '视频无法读取：{file}',
    '{file} ist nicht mehr dieselbe Aufnahme wie beim Speichern.':
        '{file} 已不是保存时的同一个录像。',
    '{file}: {n} Clip(s) angehängt.':
        '{file}：已追加 {n} 个片段。',
    'Audiomediathek':
        '音频库',
    'Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt Ton, sobald du zurück im Editor bist.':
        '音频库已在浏览器中打开，回到编辑器后，下载的曲目会显示在“声音”部分。',
    'Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:':
        '下载文件夹中的新文件，单击即可放到播放头处的 A2 上：',
    'Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene MP3s erscheinen hier darunter.':
        '在浏览器中打开 YouTube 音频库：免费的音乐和音效，可用于视频（不会被 Content ID 认领）。下载的 MP3 会显示在下方。',
    'Status, aktuelle Map und deine Runden auf einen Blick':
        '状态、当前地图和你的对局一览',
    'Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen':
        '所有标注地图：查看、手动显示、自己的图片和备注',
    'Was im Spiel erscheint, wo und wie gross':
        '游戏中显示什么、在哪里、多大',
    'Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert':
        '你的对局、击杀和等待时间，仅保存在这台电脑上',
    'Runden, Clips und Screenshots – abspielen, schneiden, aufräumen':
        '对局、片段和截图：播放、剪辑、整理',
    'Alles, was Fog Scout tut – suchen mit Strg+F':
        'Fog Scout 的所有功能，按 Ctrl+F 搜索',
    'Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche':
        '程序做了什么，供查阅和故障排除',
    'Übersicht öffnen':
        '打开概览',
    'Funktionen':
        '功能',
    'aktiv':
        '已启用',
    'wartet auf DBD':
        '正在等待 DBD',
    'nimmt auf':
        '录制中',
    'verbunden':
        '已连接',
    'verbindet …':
        '正在连接…',
    'Fehler – Details im Log':
        '错误，详见日志',
    'nur unter Windows':
        '仅限 Windows',
    'HWiNFO fehlt':
        '缺少 HWiNFO',
    'Mediensteuerung nicht verfügbar':
        '媒体控制不可用',
    'Anmeldung nötig':
        '需要登录',
    'keine Client-ID':
        '无客户端 ID',
    'Suche leeren':
        '清除搜索',
    'Runden · BP/h erst mit Match-Daten':
        '局 · 血点/时需要比赛数据',
    'Verbindung prüfen …':
        '检查连接…',
    '{n} Marken':
        '{n} 个标记',
    '1 Marke':
        '1 个标记',
    'Keine Aufnahme passt zu den Filtern oben.':
        '没有符合上述筛选条件的录像。',
    'Kein Clip passt zu den Filtern oben.':
        '没有符合上述筛选条件的片段。',
    'Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus.':
        '没有内容：日志为空，或搜索和类别隐藏了所有内容。',
    'OBS nicht verbunden':
        'OBS 未连接',
    'Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt sie.':
        '此处的击杀、逃脱和血点不包括自定义对局，角色“自定义对局”会显示它们。',
    'Keine Runden in dieser Auswahl – „Filter zurücksetzen“ zeigt wieder alle.':
        '此筛选范围内没有对局，“重置筛选”会重新显示全部。',
    'In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, Entkommen und Bloodpoints.':
        '此筛选范围内没有对局与统计页面的比赛关联，因此缺少击杀、逃脱和血点。',
    'Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        '击杀、逃脱和血点来自统计页面，为此需要设置一次比赛数据。',
    'Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende erkannt wurde). Zuletzt: {map}, {when}.':
        '未计入：{n} 次未检测到对局结束（在检测到结束之前下一张地图就出现了）。最近一次：{map}，{when}。',
    '{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und eingetragenen Farming-Gegnern erkannt.':
        '{n} 场在未运行 Fog Scout 时进行，已按比赛数据计入。“今日”不计入这些对局。此处通过与相同对手的连续短对局、满分以及已登记的刷分伙伴识别刷分。',
    '{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '{n} 次未检测到对局结束，但已按统计页面上的时长计入。',
    '{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – nicht gezählt. Zuletzt: {map}, {when}.':
        '{n} 次在对局中途读错地图（统计页面上已有一场比赛正在进行），未计入。最近一次：{map}，{when}。',
    'Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller Spielsprachen und in Abkürzungen.':
        '没有与“{text}”匹配的地图。搜索会查找所有游戏语言中的地图和领域名称以及缩写。',
    'Leert das Suchfeld und zeigt wieder alle Maps.':
        '清空搜索框并重新显示所有地图。',
    '{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n1. „API-Key holen“ und den Key hier einfügen.\n2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n3. Anhaken, wo {ki} helfen darf.':
        '只有在你点击时 {ki} 才会帮忙，而且只提出建议，经你确认后才会执行。\n1. 点击“获取 API 密钥”，把密钥粘贴到这里。\n2. 点击“充值”，{ki} 订阅在这里不适用。\n3. 勾选允许 {ki} 帮忙的地方。',
    'Zeigt in der Musikkarte, was in Spotify als Nächstes kommt. Gelesen wird nur die Warteschlange.\n1. Im Developer-Dashboard „Create app“ anlegen (API „Web API“), als Redirect URI genau {uri}\n2. Die Client-ID hier einfügen.\n3. „Mit Spotify verbinden“.':
        '在音乐卡片中显示 Spotify 接下来播放的内容。只读取播放队列。\n1. 在开发者面板中点击“Create app”（API 选“Web API”），Redirect URI 必须填写 {uri}\n2. 把 Client ID 粘贴到这里。\n3. 点击“连接 Spotify”。',
    'Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, höchstens 100 am Tag.\n1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\nFür Playlists einmal neu verbinden.':
        '片段会自动上传，对局仅在你要求时上传；在大厅或对局中从不上传，每天最多 100 个。\n1. 在 Google Cloud Console 中创建项目并启用“YouTube Data API v3”。\n2. 创建“桌面应用”类型的 OAuth 客户端，并发布同意屏幕。\n3. 在这里加载 JSON 文件，然后点击“连接 YouTube”。\n使用播放列表需要重新连接一次。',
    'Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).':
        '从 Google 在创建 OAuth 客户端后提供下载的“client_secret_….json”文件（“Download JSON”）中读取客户端 ID 和客户端密钥。该文件只会被读取并保留在原处；密钥使用 Windows 加密保存到设置中（否则只保留到你退出程序）。',
    'Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.':
        '在浏览器中打开 Google 登录页面（仅“上传视频”权限）。之后浏览器会返回 127.0.0.1，程序使用 Windows 加密将授权保存在这台电脑上（否则只保留到你退出程序）。为此它仅在登录期间在一个空闲端口上监听一次。',
    'Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.':
        '在浏览器中打开 Spotify 登录页面。你同意后，浏览器会返回 127.0.0.1，程序会保存授权（使用 Windows 加密，仅在这台电脑上，否则只保留到你退出程序）。为此它仅在登录期间在此端口上监听一次。',
    '({how})':
        '（{how}）',
    '{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird er nicht gespeichert.':
        '{ki}：API 密钥只保留到你退出程序，因为 Windows 加密不可用，所以不会保存。',
    '{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu eintragen oder „Key löschen“.':
        '{ki}：无法在这台电脑上读取已保存的密钥，请重新输入或使用“删除密钥”。',
    'OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'OBS 密码只保留到你退出程序，因为 Windows 加密不可用，所以不会保存。',
    'OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist nicht verfügbar.':
        'OBS 密码以未加密方式保存，因为 Windows 加密不可用。',
    'Spotify: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'Spotify：已连接，但只保留到你退出程序，因为 Windows 加密不可用。',
    'Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): {names}.':
        '以未加密方式保存（以前保存的，Windows 加密不可用）：{names}。',
    'YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'YouTube：客户端密钥只保留到你退出程序，因为 Windows 加密不可用，所以不会保存。',
    'YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'YouTube：已连接，但只保留到你退出程序，因为 Windows 加密不可用。',
    'nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar':
        '仅限本次会话，Windows 加密不可用',
    'unverschlüsselt gespeichert (alt)':
        '以未加密方式保存（旧）',
    'verschlüsselt gespeichert':
        '已加密保存',
    'Befehlspalette':
        '命令面板',
    'Suchen':
        '搜索',
    'Vorschläge':
        '建议',
    'OBS-Verbindung':
        'OBS 连接',
    'Port und Passwort von OBS stehen unter Verbindungen → OBS.':
        'OBS 端口和密码在“连接 → OBS”中。',
    'Qualität: {word} – {mbps} Mbit/s bei {size}':
        '画质：{word} – {size} 下 {mbps} Mbit/s',
    'Qualität: Einstellungen prüfen':
        '画质：请检查设置',
    'Qualität: gemessen wird während einer Aufnahme':
        '画质：录制时测量',
    '{words} (letzte Aufnahme)':
        '{words}（上次录像）',
    'gut':
        '良好',
    'knapp':
        '勉强',
    'matschig':
        '模糊',
    'Einstellungen prüfen':
        '请检查设置',
    'Qualität verbessern …':
        '提升画质…',
    'OBS-Werte zurücksetzen':
        '恢复 OBS 数值',
    'Aufnahmequalität':
        '录像画质',
    'In OBS einstellen':
        '在 OBS 中设置',
    'Empfohlen (in OBS einzustellen):':
        '推荐（在 OBS 中设置）：',
    'Diese Werte lassen sich nur in OBS selbst einstellen – Fog Scout zeigt, wo.':
        '这些数值只能在 OBS 中设置，Fog Scout 会告诉你在哪里设置。',
    'Einstellen geht erst nach der Aufnahme.':
        '只有在录制结束后才能更改设置。',
    'Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):':
        'Fog Scout 将在 OBS 中设置（旧数值会保留）：',
    'Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?':
        '要恢复“在 OBS 中设置”之前的 OBS 数值吗？',
    'Nichts einzustellen.':
        '无需设置。',
    'OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen.':
        'OBS 正在录制，请在录制结束后更改画质。',
    'In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten.':
        '已在 OBS 中设置，请重新启动一次 OBS，确保所有数值都生效。',
    'OBS-Einstellungen zurückgesetzt.':
        'OBS 设置已恢复。',
    'OBS nimmt mit der Qualität „wie Stream“ bzw. „klein“ auf – „Kaum unterscheidbare Qualität“ ist viel schärfer.':
        'OBS 以“与串流画质相同”或“小”画质录制，“几乎无损的质量”要清晰得多。',
    'OBS skaliert das Bild herunter ({base} → {out}) – das macht es weich.':
        'OBS 会缩小画面（{base} → {out}），这会使画面变软。',
    'OBS nimmt mit {fps} Bildern pro Sekunde auf – 60 wirken in Bewegung viel klarer.':
        'OBS 以每秒 {fps} 帧录制，60 帧在运动时看起来清晰得多。',
    'Der CPU-Encoder kommt nicht mit (übersprungene Bilder) – den Encoder der Grafikkarte nehmen.':
        'CPU 编码器跟不上（跳帧），请使用显卡的编码器。',
    'Die Bitrate ist für dieses Bild zu niedrig – die Ratensteuerung des Encoders auf CQP 18 stellen (siehe Anleitung).':
        '对于此画面码率太低，请将编码器的码率控制设为 CQP 18（见步骤）。',
    'Die Bitrate reicht knapp – mit CQP 18 bleibt das Bild auch in schnellen Szenen scharf.':
        '码率刚好够用，使用 CQP 18 时快速场景中画面也能保持清晰。',
    'Ausgabeauflösung = Basisauflösung ({size})':
        '输出分辨率 = 基础分辨率（{size}）',
    'Bildrate 60':
        '帧率 60',
    'Aufnahmequalität „Kaum unterscheidbare Qualität“':
        '录像质量“几乎无损的质量”',
    'Aufnahme nicht mehr herunterskalieren':
        '停止对录像重新缩放',
    'OBS → Einstellungen → Ausgabe (Modus „Einfach“) → Aufnahme:':
        'OBS → 设置 → 输出（模式“简单”） → 录像：',
    'Aufnahmequalität: „Kaum unterscheidbare Qualität, große Dateigröße“':
        '录像质量：“几乎无损的质量，文件巨大”',
    'Encoder: Hardware (NVENC/AMD/QSV), wenn vorhanden':
        '编码器：硬件（NVENC/AMD/QSV），如果可用',
    'Aufnahmeformat: MKV oder Hybrid-MP4':
        '录像格式：MKV 或混合 MP4',
    'Video: Ausgabeauflösung = Basisauflösung, Bildrate 60':
        '视频：输出分辨率 = 基础分辨率，帧率 60',
    'OBS → Einstellungen → Ausgabe (Modus „Erweitert“) → Reiter „Aufnahme“:':
        'OBS → 设置 → 输出（模式“高级”） → “录像”选项卡：',
    'Video-Encoder: NVIDIA NVENC H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '视频编码器：NVIDIA NVENC H.264 或 HEVC（不要选“使用串流编码器”）',
    'Ausgabe neu skalieren: aus':
        '重新缩放输出：关闭',
    'x264: Frequenzsteuerung CRF, Wert 18, Voreinstellung veryfast':
        'x264：码率控制 CRF，数值 18，预设 veryfast',
    'Frequenzsteuerung: CQP, CQ-Level 18 (HEVC 20)':
        '码率控制：CQP，CQ 级别 18（HEVC 20）',
    'Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf: zwei Durchläufe (Viertelauflösung)':
        '预设：P5: Slow（良好质量），调节：高质量，多次编码：两次（四分之一分辨率）',
    'Profil: high (HEVC: main), Keyframe-Intervall: 2 s':
        '配置：high（HEVC：main），关键帧间隔：2 秒',
    'Danach eine kurze Runde aufnehmen – die Karte zeigt die neue Bitrate.':
        '然后录制一局短对局，卡片会显示新的码率。',
    'Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt „In OBS einstellen“ ein, die alten Werte werden gemerkt.':
        '是什么让录像模糊，以及如何最好地设置 OBS。凡是能通过请求设置的（输出分辨率、帧率、简单模式的录像质量），“在 OBS 中设置”都会设置，旧数值会保留。',
    'Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.':
        '恢复“在 OBS 中设置”之前的 OBS 数值。',
    'Clips und Editor':
        '片段和编辑器',
    'Sicherung und Ordner':
        '备份和文件夹',
    'Wann aufgenommen wird':
        '何时录制',
    'Video-Encoder: AMD HW H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '视频编码器：AMD HW H.264 或 HEVC（不要选“使用串流编码器”）',
    'Frequenzsteuerung: CQP, QP-Werte 18 (HEVC 20)':
        '码率控制：CQP，QP 值 18（HEVC 20）',
    'Voreinstellung: Qualität':
        '预设：质量',
    'Video-Encoder: QuickSync H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '视频编码器：QuickSync H.264 或 HEVC（不要选“使用串流编码器”）',
    'Frequenzsteuerung: ICQ (oder CQP), Wert 18':
        '码率控制：ICQ（或 CQP），数值 18',
    'Target Usage: TU1 bis TU4 – kleiner = bessere Qualität':
        '目标用途：TU1 到 TU4，越低质量越好',
    'Video-Encoder: der Grafikkarten-Encoder (NVENC, AMF oder QuickSync), wenn OBS einen anbietet – sonst x264':
        '视频编码器：显卡的编码器（NVENC、AMF 或 QuickSync），如果 OBS 提供；否则用 x264',
    'Video-Encoder: einen eigenen wählen (nicht „Stream-Encoder verwenden“), am besten den der Grafikkarte, wenn OBS einen anbietet':
        '视频编码器：单独选择一个（不要选“使用串流编码器”），如果 OBS 提供显卡编码器则最好用它',
    'Frequenzsteuerung: gleichbleibende Qualität (CQP, CQ, ICQ oder CRF) um 18 statt einer festen niedrigen Bitrate':
        '码率控制：恒定质量（CQP、CQ、ICQ 或 CRF），约 18，而不是较低的固定码率',
    'Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.':
        '根据码率、分辨率、帧率和编解码器估算，画面内容、运动、编码器预设和源都会影响结果。',
    'Start und Meldungen':
        '启动和通知',
    'Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.':
        'Fog Scout 可以随 Windows 启动，并在通知区域（时钟旁边）静静等待，直到 DBD 运行。找到对局时，大厅通知会用声音提醒你。',
    'Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.':
        '在资源管理器中打开存放设置、对局、日志和备份的文件夹。',
    'Aus – in Einstellungen → Verbindungen → {ki} „Bilder im Bild-Editor an {ki} schicken“ einschalten und einen API-Key eintragen.':
        '已关闭：请在“设置 → 连接 → {ki}”中开启“将图片编辑器中的图片发送给 {ki}”并输入 API 密钥。',
    'Ausschnitt ausserhalb des Bildes':
        '裁剪超出图片范围',
    'Bereich unkenntlich machen ({x} %, {y} %)':
        '遮盖一个区域（{x} %，{y} %）',
    'Bilder im Bild-Editor an {ki} schicken':
        '将图片编辑器中的图片发送给 {ki}',
    'Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        '图片可能包含玩家名称：只有当你点击“建议”时才会发送给 {ki}，经过缩小且只在内存中；已打码的区域保持打码。统计问题只发送按角色、杀手、地图、区域和时段统计的计数和比率，不发送单个对局，不发送玩家名称。',
    '{ki} hat keine Antwort gegeben.':
        '{ki} 没有回答。',
    '{ki} zur Statistik fragen: „{q}“':
        '就统计问 {ki}：“{q}”',
    '{ki}: Key eingetragen, {ki} ist überall aus.':
        '{ki}：已输入密钥，但所有地方的 {ki} 都已关闭。',
    'Das Bild hat sich inzwischen geändert – bitte neu vorschlagen.':
        '图片在此期间已更改，请重新获取建议。',
    'Das Bild kann Spielernamen zeigen – es geht nur auf Klick an {ki} ({ki_host}), verkleinert und nur im Speicher.':
        '图片可能包含玩家名称：只有在点击时才会发送给 {ki}（{ki_host}），经过缩小且只在内存中。',
    'Das Bild lässt sich nicht für {ki} verkleinern.':
        '无法为 {ki} 缩小图片。',
    'Das Standbild liess sich nicht lesen – nichts gesendet.':
        '无法读取静帧，未发送任何内容。',
    'Die Statistik liess sich nicht zusammenfassen – Details im Log.':
        '无法汇总统计，详见日志。',
    'Drehung ohne Winkel':
        '旋转缺少角度',
    'Farbe ohne Werte':
        '颜色缺少数值',
    'Farbe: Helligkeit {b} %, Kontrast {c} %, Sättigung {s} %':
        '颜色：亮度 {b} %，对比度 {c} %，饱和度 {s} %',
    'In der Suche Statistik-Fragen an {ki} stellen':
        '在搜索中向 {ki} 提出统计问题',
    'Kasten ausserhalb des Bildes':
        '框超出图片范围',
    'Kippen':
        '垂直翻转',
    'Noch keine Runden – {ki} hätte nichts zum Auswerten.':
        '还没有对局，{ki} 没有可查看的内容。',
    'Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.':
        '对局太少，至少 {n} 局后才会把统计发送给 {ki}。',
    'Der Update-Ordner ist ein Link – Download abgelehnt.':
        '更新文件夹是一个链接，已拒绝下载。',
    'YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube：登录失败（{error}），请检查客户端 ID 和客户端密钥，然后再次点击“连接 YouTube”。',
    'Schickt deine Bitte und das Bild, wie es hier zu sehen ist (bereits zensierte Bereiche bleiben zensiert), an {ki}; nichts wird geändert, bevor du übernimmst.':
        '将你的要求和此处显示的图片（已打码的区域保持打码）发送给 {ki}；在你应用之前不会有任何更改。',
    'Schickt die Frage und Zähler/Quoten deiner Runden an {ki} – keine einzelne Runde, keine Namen':
        '将问题和你对局的计数/比率发送给 {ki}，不发送单个对局，不发送名称',
    'Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        '同时发送播放头处的画面（经过缩小，已打码的区域保持打码），这样 {ki} 可以例如为名称打码。画面可能包含玩家名称。',
    'Spiegeln':
        '镜像',
    'Spiegeln ohne Richtung':
        '镜像缺少方向',
    'Standbild mitsenden':
        '附带发送一张静帧',
    'Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken':
        '将片段编辑器中录像的静帧发送给 {ki}',
    'Um {deg}° drehen':
        '旋转 {deg}°',
    'Vergisst den Vorschlag; das Bild bleibt, wie es ist.':
        '放弃该建议；图片保持不变。',
    'Zensur nur mit Standbild':
        '打码只能配合静帧',
    'Zensur: {style}':
        '打码：{style}',
    'Zuschneiden auf {w} × {h} %':
        '裁剪为 {w} × {h} %',
    'unbekannte Art der Zensur':
        '未知的打码方式',
    'unbekannter Schritt':
        '未知步骤',
    'z. B. Spielernamen verpixeln, auf 16:9 zuschneiden, etwas heller':
        '例如：将玩家名称像素化，裁剪为 16:9，稍微调亮',
    'zu viele Kästen':
        '框太多',
    'Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf „Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.':
        '在图片编辑器中显示“{ki}”选项卡：你写下希望对图片做什么（将名称像素化、裁剪、调亮），点击“建议”时，你的要求和缩小后的图片会发送给 {ki}。图片可能包含玩家名称；已打码的区域保持打码。',
    'Erlaubt im grossen Clip-Editor das Häkchen „Standbild mitsenden“: dann geht das Bild an der Abspielposition mit, und {ki} kann z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        '在大片段编辑器中允许“附带发送一张静帧”勾选项：此时播放头处的画面会一并发送，{ki} 可以例如为名称打码。画面可能包含玩家名称。',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner Runden je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        '在搜索（Ctrl+F）中显示“就统计问 {ki}”行。发送的内容是你的问题以及按角色、杀手、地图、区域和时段统计的你的对局计数/比率，不发送单个对局，不发送玩家名称。',
    'Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).':
        '启动：程序启动后 {total} 秒窗口就绪（其中 {before} 秒用于启动 Python）。',
    'Haiku – am günstigsten':
        'Haiku – 最便宜',
    'Zuletzt benutzt: {model}.':
        '上次使用：{model}。',
    'Opus – am genauesten':
        'Opus – 最准确',
    'Sonnet – halber Preis':
        'Sonnet – 半价',
    'Modell':
        '模型',
    'Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat {month}. Abgerechnet wird in der {ki_site}.':
        '费用（按标价估算）：本次会话 {n} 次请求共 {session}，本月 {month}。账单在 {ki_site} 中。',
    '{ki}: Welcher Build läuft am besten?':
        '{ki}：哪套配装效果最好？',
    '{ki}: Woche zusammenfassen':
        '{ki}：总结本周',
    'Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?':
        '总结我这一周与上一周相比的情况：哪些变好了，哪些变差了？',
    'Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?':
        '我的哪些技能效果最好？杀手和幸存者分开说。',
    'Fog Scout ist abgestürzt':
        'Fog Scout 已崩溃',
    'Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.':
        'Fog Scout 于 {when} 意外结束。“复制诊断信息”会将一份包含崩溃位置的报告放到剪贴板，可在 GitHub 或聊天中报告。报告中不包含密钥、标题或服务器地址。',
    '{ki} hat keine Stelle gefunden, die heraussticht.':
        '{ki} 没有找到突出的时刻。',
    '{ki} sieht sich {n} Standbilder an …':
        '{ki} 正在查看 {n} 张静帧…',
    'Highlights finden':
        '查找精彩时刻',
    'Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu drei Stellen für einen Short. Die Bilder können Spielernamen zeigen.':
        '将剪辑的小静帧（均匀分布以及位于 F8 标记处，已打码的区域保持打码）发送给 {ki}；{ki} 会为短视频指出最多三个时刻。图片可能包含玩家名称。',
    'Schlägt vor, nur diesen Teil zu behalten – erst „Übernehmen“ ändert den Schnitt.':
        '建议只保留这一部分，只有“应用”才会更改剪辑。',
    'Namen beim Zuschauen':
        '观战时的名称',
    'Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben.':
        '在 DBD 观战时显示名称的位置放置框：左侧较高处的列表，以及顶部中间的名称，需要时可移动。',
    'Setzt einen Kasten dorthin, wo DBD im Match die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        '在对局中 DBD 显示幸存者名称的位置（游戏画面左下角）放置一个框，需要时可移动。',
    'Aufnahme zeigen':
        '显示录像',
    'Aufnahme abspielen':
        '播放录像',
    'Zu dieser Runde gibt es keine Aufnahme.':
        '此对局没有录像。',
    'Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet.':
        '此对局的录像被“录像”页面的筛选条件隐藏了。',
    'Sitzungen':
        '游戏时段',
    'Killer/Survivor':
        '杀手/幸存者',
    '{n} K':
        '{n} 杀手',
    '{n} S':
        '{n} 幸存者',
    'Ø Dauer einer Sitzung':
        '平均时段时长',
    'Ø Runden je Sitzung':
        '每个时段平均对局数',
    'Ø Warten':
        '平均等待',
    'Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung unter „Letzte Runden“.':
        '{n} 分钟内没有对局即视为一个游戏时段结束。上方的筛选条件适用：使用角色筛选时，一个时段只统计该角色的对局。平均击杀、逃脱和血点来自统计页面。双击会在“最近对局”下显示该时段的对局。',
    'Blutpunkte-Stand – letzter Wert {per}':
        '血点余额 – 最后数值{per}',
    'Cap erreicht':
        '已达上限',
    'Cap in ≈ {n} Runden':
        '约 {n} 局后达到上限',
    'Cap: {cap}':
        '上限：{cap}',
    'Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.':
        '尚未读取到血点余额，它会在对局结束后从大厅读取。',
    '{when}: Stand {bp} BP':
        '{when}：余额 {bp} 血点',
    '+{n} Level':
        '+{n} 级',
    '+{n} P':
        '+{n} 威望',
    'Eine Zeile oben anklicken, um den Verlauf zu sehen.':
        '单击上方某一行可查看趋势。',
    'Keine Matches mit Prestige in dieser Auswahl.':
        '此筛选范围内没有带威望的比赛。',
    'Level':
        '等级',
    'Matches':
        '比赛',
    'Noch kein Prestige in dieser Auswahl – es kommt aus den Match-Daten (Userscript ab Version 3).':
        '此筛选范围内尚无威望，它来自比赛数据（用户脚本版本 3 或更新）。',
    'Prestige':
        '威望',
    'Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: Level pro Woche in den letzten {days} Tagen – daraus folgt die Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur Charaktere aus deinen Match-Daten.':
        '点击一行可查看该角色的走势。速度：最近 {days} 天每周提升的等级，据此估算到下一声望等级的时间。只统计你的比赛数据中出现的角色。',
    'Prestige von {name} {per}':
        '{name} 的威望{per}',
    'Zuletzt':
        '最近一次游玩',
    'Zuwachs':
        '提升',
    '{when}: Prestige {p} · Level {level}':
        '{when}：威望 {p} · 等级 {level}',
    '+{n} weitere':
        '另有 {n} 个',
    'Charaktere':
        '人物',
    'Höchster':
        '最高',
    'Level diese Woche':
        '本周等级',
    'Main':
        '主玩',
    'Meilenstein: {name} ist jetzt Prestige {p}':
        '里程碑：{name} 现在是威望 {p}',
    'Nächstes P':
        '下一威望',
    'P100 erreicht':
        '已达到 P100',
    'Prestige gesamt':
        '威望总计',
    'alle Charaktere':
        '所有人物',
    'seit Montag':
        '自周一起',
    '{k} Killer · {s} Survivor':
        '{k} 杀手 · {s} 幸存者',
    '{name} ist jetzt Prestige {p}':
        '{name} 现在是威望 {p}',
    '{name} · Level {level}':
        '{name} · 等级 {level}',
    '{n} Level/Woche':
        '{n} 级/周',
    '≈ 1 Tag':
        '约 1 天',
    '≈ 1 Woche':
        '约 1 周',
    '≈ {n} Tage':
        '约 {n} 天',
    '≈ {n} Wochen':
        '约 {n} 周',
    '{n} Charaktere':
        '{n} 个人物',
    'P100':
        'P100',
    '{n}× Killer':
        '{n} 次杀手',
    '{n}× Survivor':
        '{n} 次幸存者',
    '{n}× Farming':
        '{n} 次刷分',
    '{n}× Custom Game':
        '{n} 次自定义对局',
    '{n}× ohne Rolle':
        '{n} 次无角色',
    'Zeigt, was diese Kachel zählt':
        '显示此卡片统计的内容',
    'Diese Runden sind durch die Filter der Statistik ausgeblendet.':
        '这些对局被统计的筛选条件隐藏了。',
    'Automatisch (zuletzt benutztes Gerät)':
        '自动（最近使用的设备）',
    'Dunkle Fläche hinter den Eingaben':
        '输入后面的深色背景',
    'EINGABEN':
        '输入',
    'Eingaben im Spiel':
        '游戏中的输入',
    'Gamepad':
        '手柄',
    'Gerät':
        '设备',
    'Tastatur und Maus':
        '键盘和鼠标',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.':
        '在按键后面加一块带圆角的半透明深色背景。',
    'wartet auf eine Runde':
        '正在等待对局',
    'Eingaben mit der Aufnahme speichern (für den Clip-Editor)':
        '随录像保存输入（供片段编辑器使用）',
    'Gelesen werden nur W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad – nur während einer Runde und nur, solange DBD vorne ist. Gesendet wird nichts; gespeichert nur mit dem Häkchen oben, als Datei neben der eigenen Aufnahme.':
        '只读取 W、A、S、D、Q、E、R、Space、Shift、Ctrl、鼠标按键和手柄，只在对局中且 DBD 处于前台时读取。不发送任何内容；只有勾选上方的框时才会保存，作为文件放在你自己的录像旁边。',
    'Aus der Datei neben der Aufnahme (Overlay › Eingaben › „Eingaben mit der Aufnahme speichern“). Clips aus F8 haben keine.':
        '来自录像旁边的文件（悬浮窗 › 输入 › “随录像保存输入”）。F8 片段没有该文件。',
    'Die Karte mit den gedrückten Tasten der Runde kommt ins fertige Video – an der gewählten Ecke, im Takt des Schnitts (Tempo und Rückwärts eingerechnet).':
        '带有对局中按住按键的卡片会进入完成的视频，位于所选的角落，与剪辑同步（包括速度和倒放）。',
    'Dunkle Fläche hinter den Tasten':
        '按键后面的深色背景',
    'Ecke':
        '角落',
    'Eine halb durchsichtige dunkle Fläche hinter der Karte.':
        '在卡片后面加一块半透明深色背景。',
    'Eingaben im Export zeigen':
        '在导出中显示输入',
    'Höhe der Karte im Verhältnis zur Bildhöhe.':
        '卡片高度相对于画面高度的比例。',
    'Welche Ansicht die Karte zeigt – automatisch das Gerät, das gerade benutzt wurde.':
        '卡片显示哪种视图，自动选择刚刚使用的设备。',
    'Wo die Karte im Bild liegt.':
        '卡片在画面中的位置。',
    '{ki} baut einen Short aus {n} Standbildern …':
        '{ki} 正在用 {n} 张静帧制作短视频…',
    'Clip um Moment':
        '围绕时刻的片段',
    'Der Schnitt hat sich inzwischen geändert – bitte noch einmal.':
        '剪辑在此期间已更改，请重试。',
    'Der Schnitt wird der markierte Moment ({before} s davor bis {after} s danach).':
        '剪辑变为所选时刻（之前 {before} 秒到之后 {after} 秒）。',
    'Die Bilder liessen sich nicht lesen.':
        '无法读取图片。',
    'F8-Marke':
        'F8 标记',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden.':
        '现在无法执行，请先完成当前编辑。',
    'Kein Ladebildschirm am Anfang oder Ende gefunden.':
        '开头或结尾没有找到加载界面。',
    'Kein Leerlauf gefunden.':
        '没有找到空闲片段。',
    'Ladebildschirm abschneiden':
        '剪掉加载界面',
    'Leerlauf kürzen':
        '修剪空闲时间',
    'Momente':
        '时刻',
    'Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst „Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen.':
        '将找到的时刻处的静帧（根据按键、游戏声音和 F8 标记，仅以数字表示）和剪辑发送给 {ki}；{ki} 会建议一个完整的短视频：范围、慢动作、标题、字幕。只有“应用”才会更改剪辑。图片可能包含玩家名称。',
    'Schneidet Stellen heraus, an denen mindestens {n} s nichts gedrückt war (aus den Eingaben der Aufnahme) – ein Schritt zum Rückgängigmachen.':
        '剪掉至少 {n} 秒内没有按住任何按键的部分（根据录像的输入），一个撤销步骤。',
    'Sehe mir Anfang und Ende an …':
        '正在查看开头和结尾…',
    'Short vorschlagen':
        '建议短视频',
    'Sieht sich die ersten und letzten {n} s an und schneidet einen schwarzen Anfang oder ein schwarzes Ende weg – ein Schritt zum Rückgängigmachen.':
        '查看开头和结尾的 {n} 秒，剪掉黑屏的开头或结尾，一个撤销步骤。',
    'laut':
        '响亮',
    'viele Tasten':
        '按键多',
    '{n} Leerlauf-Stelle(n) gekürzt ({seconds} s) – Strg+Z macht es rückgängig.':
        '已修剪 {n} 段空闲片段（{seconds} 秒），Ctrl+Z 可撤销。',
    '{n} schwarze Stelle(n) abgeschnitten ({seconds} s) – Strg+Z macht es rückgängig.':
        '已剪掉 {n} 段黑屏片段（{seconds} 秒），Ctrl+Z 可撤销。',
    'Anordnen':
        '排列',
    'Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · Tab = nächstes Element · Esc = fertig':
        '排列中（游戏中也可以）：拖动元素 · 方向键 = 微调（Shift = 10 像素） · Tab = 下一个元素 · Esc = 完成',
    'Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. Strg+Mausrad ändert die Grösse, Esc beendet.':
        '排列：用鼠标拖动每个元素，在预览中和游戏中都可以。Ctrl+滚轮更改大小，Esc 结束。',
    'Automatisch: im schwarzen Rand neben dem Spielbild bzw. neben dem DBD-Fenster. Frei platzieren: „Anordnen“ oder eine Schnellposition.':
        '自动：位于游戏画面旁的黑边中或 DBD 窗口旁边。如需自由放置：“排列”或快速位置。',
    'CPU, GPU, RAM':
        'CPU、GPU、RAM',
    'Callout-Karte der Map':
        '当前地图的标注地图',
    'Die Linien in der Vorschau mit „Anordnen“ ziehen – Karte, Systemwerte, Heute und Musik bleiben im Balken dazwischen.':
        '使用“排列”在预览中拖动这些线，地图、系统数值、今日和音乐会保持在黑边中两线之间。',
    'Elemente':
        '元素',
    'Entsperren: wieder verschiebbar':
        '解锁：可以再次移动',
    'Fokus':
        '焦点',
    'Frei platzieren: „Anordnen“, eine Schnellposition oder Vorgabe „eigene Position“.':
        '如需自由放置：“排列”、快速位置或设置“自定义位置”。',
    'Gesperrt – erst entsperren':
        '已锁定，请先解锁',
    'Gilt für alle Elemente':
        '适用于所有元素',
    'Grenzen und Platz':
        '边界和空间',
    'Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen':
        '边界线：拖到黑边中元素可以到达的位置',
    'Grösse und Deckkraft':
        '大小和不透明度',
    'Grösse von {name}: Ecke ziehen':
        '{name} 的大小：拖动角落',
    'Klick auf ein Element wählt es. Mit „Anordnen“: Element ziehen = verschieben (der gestrichelte Rahmen zeigt, wo es landet), an der Ecke ziehen oder Strg+Mausrad = Grösse, Rechtsklick = Menü. Ende mit „Fertig“ oder Esc.':
        '单击元素即可选中它。使用“排列”时：拖动元素 = 移动（虚线框显示其落点），拖动其角落或 Ctrl+滚轮 = 大小，右键单击 = 菜单。用“完成”或 Esc 结束。',
    'Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel':
        '单击选中元素 · “排列”开启移动，在这里和游戏中都可以',
    'Klick wählt {name}':
        '单击选中 {name}',
    'Layout für {size}':
        '{size} 的布局',
    'Läuft gerade':
        '正在播放',
    'Mitte':
        '中间',
    'Nach {where} legen (mit Rand)':
        '放到{where}（留有边距）',
    'Runden und Zeit heute':
        '今日对局和时间',
    'Schnellposition':
        '快速位置',
    'Sperren':
        '锁定',
    'Sperren: im Modus „Anordnen“ nicht mehr verschiebbar':
        '锁定：在“排列”中不再移动',
    'Stil, Abstand, Grenzen':
        '样式、间距、边界',
    'Tasten und Gamepad':
        '按键和手柄',
    'Timer, Bilanz, Server':
        '计时器、战绩、服务器',
    'Verhalten':
        '行为',
    'Zeilen':
        '行',
    'Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)':
        '回到自动位置（在黑边中，其他元素旁边）',
    'eigener Platz':
        '自定义位置',
    'eingerastet':
        '已吸附',
    'graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        '黑边中的灰线 = 边界（关闭），拖动其中一条即可开启',
    'links Mitte':
        '左侧中间',
    'oben Mitte':
        '顶部中间',
    'rastet an Mitte, Balken und anderen ein (Alt = frei)':
        '吸附到中间、黑边和其他元素（Alt = 自由）',
    'rechts Mitte':
        '右侧中间',
    'unten Mitte':
        '底部中间',
    '{name} entsperrt.':
        '{name} 已解锁。',
    '{name} gesperrt – bleibt beim Anordnen, wo es ist.':
        '{name} 已锁定，排列时保持原位。',
    '{name} ist gesperrt – das Schloss in der Liste löst es':
        '{name} 已锁定，列表中的锁可将其解锁',
    '{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü':
        '{name}：拖动 = 移动 · 角落或 Ctrl+滚轮 = 大小 · 右键单击 = 菜单',
    'Üblicher Platz':
        '常规位置',
    '„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.':
        '“测试悬浮窗”会立即显示地图，使用“排列”可将其拖到那里。',
    'Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. Esc oder nochmal klicken beendet es.':
        '仅预览：列表和设置隐藏，导航变窄，整个区域用于排列。按 Esc 或再次单击结束。',
    'Englisch':
        '英语',
    'Deutsch':
        '德语',
    'Französisch':
        '法语',
    'Spanisch':
        '西班牙语',
    'Spanisch (Mexiko)':
        '西班牙语（墨西哥）',
    'Italienisch':
        '意大利语',
    'Polnisch':
        '波兰语',
    'Portugiesisch (Brasilien)':
        '葡萄牙语（巴西）',
    'Türkisch':
        '土耳其语',
    'Spielsprache selbst erkennen und anhaken':
        '自动识别并勾选游戏语言',
    'Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.':
        '已识别游戏语言{lang}（横幅“{text}”）——已自动勾选。',
    'Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. Nur am Rundenstart, nie mitten im Match.':
        '如果 DBD 使用的语言未在此勾选，而地图横幅明确对应该语言中的某张地图，Fog Scout 会自动勾选该语言——地图会在同一局中显示。仅在对局开始时进行，绝不会在对局中途进行。',
    'Russisch':
        '俄语',
    'Chinesisch (vereinfacht)':
        '简体中文',
    'Chinesisch (traditionell)':
        '繁体中文',
    'Japanisch':
        '日语',
    'Koreanisch':
        '韩语',
    'Zuordnen zu':
        '归类到',
    'Gruppieren nach':
        '分组依据',
    'Killer-Perk {n}':
        '杀手技能 {n}',
    'Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst du unter „Standbild“ ein oder ziehst seinen Rand.':
        '静帧没有可剪切的开头和结尾——请在“静帧”中设置其时长，或拖动其边缘。',
    '100 % entkommen · leer = weniger als {n} Runden':
        '100 % 逃脱 · 空白 = 少于 {n} 局',
    '{row} · {column}: {value} ({n} Runden)':
        '{row} · {column}：{value}（{n} 局）',
    'Verbindung und Ergebnis':
        '连接与结果',
    'Verbindung':
        '连接',
    'Killer-Runden':
        '杀手对局',
    'Survivor-Runden':
        '逃生者对局',
    'BP ohne':
        '不带时 BP',
    'Perk-Paar':
        '技能组合',
    'Form':
        '状态',
    'Runde der Sitzung':
        '本次游戏的第几局',
    'Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): Lässt du nach ein paar Runden nach?':
        '按星期和时段（每 {h} 小时一块）统计的结果，来自统计页面——每格至少需要 {n} 局。下面按对局在本次游戏中的位置统计（{m} 分钟没有对局即结束一次游戏）：几局之后你会不会状态下滑？',
    'Überleben':
        '存活',
    'Ø überlebt':
        '平均存活',
    'Gegnerischer Killer':
        '对手杀手',
    'Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur Survivor-Matches, die beide Werte kennen.':
        '你作为逃生者经历了比赛的多少：你在比赛中的时间除以统计页面上的比赛总时长（用户脚本版本 3 起）。仅统计两个值都已知的逃生者比赛。',
    'Ping unter {n} ms':
        '延迟低于 {n} 毫秒',
    'Ping {lo}–{hi} ms':
        '延迟 {lo}–{hi} 毫秒',
    'Ping über {n} ms':
        '延迟高于 {n} 毫秒',
    'mit Aussetzern':
        '有中断',
    'ohne Aussetzer':
        '无中断',
    'Killer – Ø Kills nach Wochentag und Uhrzeit':
        '杀手——按星期和时段的平均击杀',
    'Survivor – Anteil entkommen nach Wochentag und Uhrzeit':
        '逃生者——按星期和时段的逃脱比例',
    'Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von dort (Einstellungen → Match-Daten).':
        '此筛选中还没有带统计页面结果的对局——击杀和逃脱数据来自那里（设置 → 比赛数据）。',
    '{n}. Runde':
        '第 {n} 局',
    'ab der {n}. Runde':
        '第 {n} 局及以后',
    "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "此筛选中还没有带总时长的逃生者比赛——统计页面从用户脚本版本 3 起提供（设置 → 比赛数据 → 官方比赛数据 → “安装脚本”）。",
    '{share} des Matches':
        '比赛的 {share}',
    '{n} Survivor-Matches':
        '{n} 场逃生者比赛',
    'Killer – Median Wartezeit {per}':
        '杀手——等待时间中位数{per}',
    'Survivor – Median Wartezeit {per}':
        '逃生者——等待时间中位数{per}',
    '{when}: Median {time} · {n} Runden':
        '{when}：中位数 {time} · {n} 局',
    'Keine Wartezeiten dieser Rolle in dieser Auswahl.':
        '此筛选中没有该角色的等待时间。',
    'Zeile FPS (HWiNFO)':
        'FPS 行（HWiNFO）',
    'Punkte-Ansicht': '分数显示',
    'Ringe mit Symbolen': '带图标的圆环',
    'Balken': '条形',
    'Eine Zeile': '单行',
    'Gezählte Punkte je Kategorie (Score Events)': '按类别统计的分数（得分事件）',
    'Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts (BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).':
        '在计时器下方显示本局各类别的分数，由右上角的得分事件统计（BRU/DEV/HUN/SAC 或 OBJ/SUR/ALT/BOL，单位为千；MAX = 类别已满）。',
    'Zuletzt auf dieser Map (Datum, Ergebnis)':
        '上次在此地图（日期、结果）',
    'Serie der laufenden Sitzung (ab 3K / Entkommen)':
        '当前游戏时段的连胜（3 杀起 / 逃脱）',
    'Zuletzt hier: {date} · {result}':
        '上次在此：{date} · {result}',
    'Zuletzt hier: {date}':
        '上次在此：{date}',
    '{n} × ENTKOMMEN':
        '{n} × 逃脱',
    'SERIE ':
        '连胜 ',
    'Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.':
        '在系统数值中显示/隐藏此行：每秒帧数，仅当 HWiNFO 测量时（从 HWiNFO 的共享内存读取，绝不读取游戏）。默认关闭。',
    'Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.':
        '在战绩下方显示你上次在此地图游玩的时间——若该局已关联统计页面的数据，则附带结果（击杀数或逃脱），否则只显示日期。',
    'Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der laufenden Sitzung – Farming zählt nicht.':
        '在“今天”中添加一行“连胜”：当前游戏时段中连续获胜（杀手，3 杀起）或逃脱（幸存者）的次数；刷分不计入。',
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'GitHub-Limit erreicht – erneut ab {time}':
        '已达到 GitHub 请求上限 – 请于 {time} 后重试',
    'Platz für ca. {n} Runden':
        '约可再录 {n} 局',
    'Platz für ca. 1 Runde':
        '约可再录 1 局',
    'Aufnahmen nachtragen …':
        '补录遗漏的录像 …',
    'Aufnahmen nachtragen':
        '补录遗漏的录像',
    'Marken-Clips abbrechen':
        '停止生成标记片段',
    'Marken als einzelne Clips speichern':
        '将标记保存为单独片段',
    'Während einer Aufnahme wird nichts nachgetragen.':
        '录制进行中，不会补录任何内容。',
    'Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner.':
        '录制进行中，不会补录任何内容 – OBS 正在向录像文件夹写入。',
    'Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, geschrieben in den letzten {days} Tagen).':
        '未发现没有条目的视频（搜索范围：录像文件夹和“Farming”，最近 {days} 天内写入）。',
    '{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf (weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite Aufnahmen.':
        '录像文件夹中有 {n} 个视频（{size}）不属于任何录像：\n{list}\n\n要把它们作为无地图的录像加入列表吗？文件不会被重命名，Fog Scout 也绝不会自动清理它们（无论空间不足还是刷分天数到期）——只有你能在“录像”页面删除它们。',
    'Nachtragen':
        '补录',
    'Marken-Clips: {done} von {total} …':
        '标记片段：{done} / {total} …',
    'Marken-Clips werden abgebrochen …':
        '正在停止生成标记片段 …',
    'Marken-Clips werden vorbereitet …':
        '正在准备标记片段 …',
    'Marken-Clips fehlgeschlagen: {error}':
        '标记片段生成失败：{error}',
    'Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.':
        '标记片段：已保存 {made} 个，已存在 {there} 个，失败 {failed} 个。',
    'Aufnahmen nachgetragen: {n}':
        '已补录录像：{n}',
    'Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste.':
        '未补录任何内容 – 文件已不存在或已在列表中。',
    'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.':
        '在录像文件夹（及“Farming”）中查找最近 30 天内不属于任何录像的视频 – 例如 OBS 自己命名的文件或崩溃后的残留 – 确认后将其作为无地图的录像加入。不会重命名或删除任何文件。',
    'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.':
        '在当前片段剪完后停止“将标记保存为单独片段”；已完成的片段会保留。',
    'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.':
        '为本局的每个 F8 标记剪出一个片段（时长与即时片段相同，截至标记处，不重新编码），保存到“Clips”文件夹。已有片段的标记会被跳过。',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm.':
        '比赛开始后未识别到地图横幅 – “扫描屏幕”（{keys}）会在屏幕上查找地图名称。',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf dem Bildschirm.':
        '比赛开始后未识别到地图横幅 – 控制窗口中的“扫描”会在屏幕上查找地图名称。',
    'Map nicht erkannt':
        '未识别地图',
    'Wartezeit gegen EST.':
        '等待时间与 EST. 对比',
    'Median Abweichung':
        '偏差中位数',
    'Innerhalb ±1 min':
        '±1 分钟内',
    'Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: + = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat.':
        '实际等待时间减去 DBD 在开始搜索时显示的估计 “EST.”：+ = 比估计等得更久。仅包括程序看到其搜索的对局。',
    'Ladezeit':
        '加载时间',
    'Ø Ladezeit':
        '平均加载',
    'Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit.':
        '从找到大厅到加载画面结束（包括在大厅中的等待）– 仅当程序两者都看到时。自定义游戏没有加载时间。',
    'Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.':
        '此选择中还没有同时带有等待时间和 EST. 的对局。',
    'Noch keine Ladezeiten in dieser Auswahl.':
        '此选择中还没有加载时间。',
    'Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde':
        '对局开始后未识别到地图横幅时提醒',
    'Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.':
        '加载画面结束一分钟后仍没有地图横幅时，Fog Scout 每局提醒一次如何用“扫描屏幕”补救——带提示音和通知，即使 DBD 在前台；自定义对局中从不提醒。',
    # 1.57: the other survivors' loadouts
    'Als Survivor zeigt Dead by Daylight im Pausenmenü (Esc), was die anderen Survivor mitnehmen. Fog Scout liest das nur aus dem Bild, solange das Menü offen ist (ein paar Blicke je Runde), und zeigt die Perks danach als Raute neben jedem Mitspieler – Item und Add-ons auf Wunsch daneben. Als Killer zeigt das Menü nur die Opfergaben der Survivor – die stehen dann neben ihnen. Nichts wird gespeichert oder gesendet; Spielernamen liest es nur, um gleich aussehende Survivor auseinanderzuhalten, und nur im Arbeitsspeicher. Einmal kurz Esc drücken reicht.':
        '作为幸存者时，Dead by Daylight 的暂停菜单（Esc）会显示其他幸存者携带的配装。Fog Scout 只在菜单打开时从画面读取（每局看几眼），之后在每位队友旁以菱形显示技能——可选在旁边显示道具和配件。作为杀手时菜单只显示幸存者的祭品——随后显示在他们旁边。不保存、不发送任何东西；只为区分外观相同的幸存者才读取玩家名字，且只在内存中。按一次 Esc 即可。',
    'Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.':
        '比赛中按一次 Esc——Fog Scout 从菜单画面读取其他幸存者的配装（作为杀手时读取他们的祭品），之后显示在他们旁边。不保存也不发送任何内容。',
    'Opfergabe neben den Perks':
        '在技能旁显示祭品',
    'Item und Add-ons neben den Perks':
        '在技能旁显示道具和配件',
    'LOADOUTS':
        '配装',
    'Loadouts':
        '配装',
    'Loadouts der Mitspieler':
        '队友配装',
    'Loadouts der Mitspieler aus dem Menü gelesen ({n} Perks).':
        '已从菜单读取队友配装（{n} 个技能）。',
    'Opfergaben der Survivor aus dem Menü gelesen ({n}).':
        '已从菜单读取幸存者祭品（{n} 个）。',
    'Neben der Survivor-Liste':
        '幸存者列表旁',
    'Perks der Mitspieler':
        '队友技能',
    # 1.57.3: the loadouts' look
    'In einer Reihe':
        '排成一行',
    'Bild aus dem Menü (wie im Spiel)':
        '菜单中的图像（与游戏中相同）',
    'Erkannte Perks (eigene Icons)':
        '识别出的技能（自带图标）',
    'Raute (2×2)':
        '菱形（2×2）',
    'Unter dem Namen':
        '在名字下方',
    'Neben der Liste stehen die Perks als Raute, unter dem Namen in einer Reihe; die Darstellung ist an einer eigenen Position wählbar.':
        '在列表旁技能显示为菱形，在名字下方显示为一行；只有自定义位置时可以选择外观。',
    # 1.57.4: offerings
    'Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.':
        '祭品以小六边形显示在技能旁，隐藏的显示为“?”。作为杀手时只显示幸存者的祭品——不勾选则什么都不显示。',
    'Das Item und seine zwei Add-ons als kleine Felder neben den Perks.':
        '道具及其两个配件以小方块显示在技能旁。',
    # 1.57.49: on / off switches of the overlay elements
    'Ein oder aus':
        '开启或关闭',
    'Ein – zum Ausschalten klicken':
        '已开启 – 点击关闭',
    'Aus – zum Einschalten klicken':
        '已关闭 – 点击开启',
    'Infos im Overlay eingeblendet.':
        '已在叠加层中显示信息。',
    'Infos im Overlay ausgeblendet.':
        '已在叠加层中隐藏信息。',
    'Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        '现在无法重启：正在进行对局、OBS 正在录制或正在保存剪辑。请稍后再试。',
    "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen.":
        "录像是黑屏 – 只有叠加层，没有游戏画面（连续第 {n} 局）：{file}。OBS 不再显示 DBD：请重启 DBD 或 OBS，并在 DBD 的“图像”设置中选择“窗口化全屏”。",
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten.':
        '录像只有静止画面（连续第 {n} 局）：{file}。OBS 没有录制正在运行的游戏 – 是卡住的窗口或其他窗口（例如启动器）：请重启 DBD 或 OBS。',
    'Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert (ohne Zugangsdaten). Das Programm startet danach neu.':
        '将所有设置恢复为出厂状态？对局、比赛数据、自己的图片和备注会保留；当前设置会先保存到 backup（不含凭据）。之后程序会重新启动。',
    'settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.':
        'settings.json：不合适的值已替换为默认值：{names}。',
    'Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als settings.json.broken erhalten. Danach Fog Scout neu starten.':
        '将设置恢复为默认值？旧文件会保留为 settings.json.broken。之后请重新启动 Fog Scout。',
    'Die Einstellungen konnten nicht zurückgesetzt werden.':
        '无法重置设置。',
    'Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).':
        '无法保存设置——未重置任何内容（{error}）。',
    'Einstellungen vor dem Zurücksetzen gesichert: {name}':
        '重置前已保存设置：{name}',
    'Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        '配合 OBS，Fog Scout 会自动录制每个对局，并按地图和角色命名。F8 保存片段，编辑器负责剪辑。',
    # 1.57.73: the overlay element "Diagramme" (charts.py, app_charts.py)
    'Altruismus':
        '利他',
    'BLOODPOINTS':
        '血点',
    'Bilanz auf dieser Map':
        '此地图战绩',
    'Bloodpoints bis zur Obergrenze':
        '血点距上限',
    'Brutalität':
        '残暴',
    'CPU':
        'CPU',
    'CPU-Last':
        'CPU 负载',
    'DIAGRAMME':
        '图表',
    'DIESE MAP':
        '此地图',
    'Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor tot oder entkommen.':
        '你在本局地图上同一角色的对局：作为杀手时 0 到 4 杀各几次，作为幸存者时死亡或逃脱。',
    'Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.':
        '上次在大厅读取的血点余额，以进度条显示，上限 500 万。',
    'Diagramme':
        '图表',
    'Die Auslastung des Prozessors in den letzten zehn Minuten.':
        '最近十分钟的处理器负载。',
    'Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).':
        '最近十分钟的 FPS——仅在 HWiNFO 运行时（与系统数值相同）。',
    'Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.':
        '今天每局杀手对局的击杀数，最新一局为浅色——来自统计页面的比赛数据。',
    'Die Temperatur der Grafikkarte in den letzten zehn Minuten.':
        '最近十分钟的显卡温度。',
    'Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte (Einstellungen → Erkennung).':
        '右上角按你角色的类别统计的分数，满分 10,000——需要开启分数统计（设置 → 识别）。',
    'Dunkle Fläche hinter den Diagrammen':
        '图表后的深色背景',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.':
        '图表后方带圆角的半透明深色背景。',
    'LETZTE 10':
        '最近 10 局',
    'FPS':
        'FPS',
    'FPS-Verlauf (HWiNFO)':
        'FPS 变化（HWiNFO）',
    'Letzte 10 Runden (gut, mittel, schlecht)':
        '最近 10 局（好、中、差）',
    'GPU':
        'GPU',
    'Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, leerer Ring: noch ohne Match-Daten.':
        '绿色：杀手 3 杀及以上 / 幸存者逃脱；灰色：2 杀；红色：更少 / 死亡；空心圆：暂无比赛数据。',
    'Hinterlist':
        '狡诈',
    'Höchstens {n} Diagramme auf einmal – mehr passt nicht in den Balken.':
        '最多同时 {n} 个图表——更多放不进黑边。',
    'Jäger':
        '猎手',
    'KILLS HEUTE':
        '今日击杀',
    'Kills heute je Runde (Killer)':
        '今日每局击杀（杀手）',
    'Kühnheit':
        '胆量',
    'Opferung':
        '献祭',
    'PUNKTE':
        '分数',
    'Ping, Punkte, Kills …':
        '延迟、分数、击杀……',
    'Punkte dieser Runde je Kategorie':
        '本局各类别分数',
    'RUNDENZEIT':
        '对局时长',
    'Rundenzeit gegen den Schnitt der Map':
        '对局时长与该地图平均对比',
    'SUCHE HEUTE':
        '今日匹配',
    'Schnitt':
        '平均',
    'Suchzeit heute je Runde':
        '今日每局匹配时间',
    'Welche Diagramme':
        '显示哪些图表',
    'Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.':
        '本局已进行的时长，旁边是你在此地图上对局的平均时长。',
    'Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.':
        '今天每局开始前在大厅匹配所用的时间。',
    'Ziel':
        '目标',
    'entk.':
        '逃脱',
    'jetzt':
        '当前',
    '{w} von {n}':
        '{n} 中 {w}',
    'Ø {n}':
        '平均 {n}',
    'Ø {t}':
        '平均 {t}',
    # 1.57.74: looks and density of the charts
    'Dichte':
        '密度',
    'Kartentisch':
        '地图桌',
    'Glas':
        '玻璃',
    'Kompakt (eine Zeile je Diagramm)':
        '紧凑（每个图表一行）',
    'Normal (Diagramm unter dem Titel)':
        '普通（图表在标题下方）',
    'Aussehen':
        '外观',
    # 1.57.75: views of the system values (sysview)
    'Zeilen (wie bisher)':
        '行（与之前相同）',
    'Kurven (FPS, GPU, CPU)':
        '曲线（FPS、GPU、CPU）',
    'Messleisten':
        '量表条',
    'Zwei Zeilen (kompakt)':
        '两行（紧凑）',
    'gedrosselt':
        '已降频',
    # 1.57.76: the overview follows the game, columns "Betrieb"
    'Aufnahmen öffnen':
        '打开录像',
    'Custom Game – Lobby':
        '自定义游戏 – 大厅',
    'Dead by Daylight läuft nicht':
        'Dead by Daylight 未运行',
    'Fenster':
        '窗口',
    'Map erkannt':
        '已识别地图',
    'Platz':
        '空间',
    'Runde beendet':
        '对局结束',
    'Spielsprachen':
        '游戏语言',
    'Suche läuft':
        '正在匹配',
    'Wartet auf das Map-Banner':
        '等待地图横幅',
    'heiss':
        '过热',
    'im grünen Bereich':
        '一切正常',
    'keine Werte ohne Spiel':
        '游戏未运行时无数值',
    'warm':
        '偏热',
    'Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.':
        '打开“录像”页面，查看你的对局、剪辑和截图。',
    'Details':
        '详情',
    'Verlauf – Runden pro Stunde':
        '趋势 – 每小时对局数',
    'Verlauf – Runden pro Tag':
        '趋势 – 每天对局数',
    'Verlauf – Runden pro Woche':
        '趋势 – 每周对局数',
    'Wann du spielst – Runden nach Wochentag und Uhrzeit':
        '你何时游玩 – 按星期和时段的对局数',
    '{row} · {column}: {n} Runden':
        '{row} · {column}：{n} 局',
    '{when}: {n} Runden':
        '{when}：{n} 局',
    'Öffnet die ausführliche Ansicht dazu.':
        '打开对应的详细视图。',
    'Dunkel (Hens)':
        '深色（Hens）',
    'Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen „Dunkel“.':
        'hens333.com 的深色地图（Lethia 和 diesermerlin），原样使用 – 游戏中同样生效。自己的图片和没有深色版本的地图使用“深色”。',
    'Öffnet das Log.':
        '打开日志。',
    'Navigation ausklappen':
        '展开导航',
    'Navigation einklappen (nur Symbole)':
        '折叠导航（仅图标）',
    'Zurück zu {page}':
        '返回{page}',
    'Öffnet die Seite {page}.':
        '打开“{page}”页面。',
    'Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.':
        '打开计算器：根据技能、物品和配件计算修理、治疗等时间。',
    'Schliesst die gewählte Map (Esc).':
        '关闭所选地图（Esc）。',
    'Kacheln':
        '平铺',
    'Liste':
        '列表',
    'Hell':
        '浅色',
    'Über':
        '关于',
    'Über Fog Scout':
        '关于 Fog Scout',
    'Farbthema „Kartentisch“':
        '配色“地图桌”',
    'Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.':
        '独立外观：深绿色表面、纸色文字、琥珀色强调。上方的色块会恢复使用该颜色的普通外观。',
    'Stand der Verbindungen':
        '连接状态',
    'Einrichten':
        '设置',
    'Map A–Z':
        '地图 A–Z',
    'Grösste zuerst':
        '最大的在前',
    'Sortierung':
        '排序',
    'Häufigste Maps – letzte {n} Tage':
        '最常玩的地图——最近 {n} 天',
    'Kills der letzten Killer-Runden':
        '最近几局杀手的击杀数',
    'Rollen – letzte {n} Tage':
        '角色——最近 {n} 天',
    'Wann du spielst – letzte {n} Tage':
        '你的游玩时间——最近 {n} 天',
    'ohne Rolle':
        '无角色',
    '{when} · {who} · {map}: {n} Kills':
        '{when} · {who} · {map}：{n} 次击杀',
    'Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle.':
        '在大编辑器中打开该片段——相同的范围，相同的位置。',
    'Add-on {n}':
        '配件 {n}',
    'Beispiel laden':
        '载入示例',
    'Einsetzen':
        '放入',
    'Für alle übernehmen':
        '应用到全部',
    'Perk {n}':
        '技能 {n}',
    'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.':
        '把这个技能放进为其推荐的配装中第一个空位。',
    'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.':
        '用一个常见情形填满计算器（四名逃生者修发电机，对抗一名杀手）——用于试用。当前的选择会丢失。',
    'Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt).':
        '将这张地图顺时针旋转 90°（按地图记住）。',
    'Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten.':
        '为这张地图选择自己的图片——自带的图片会保留。',
    'Öffnet die Statistik.':
        '打开统计。',
    'Alle zeigen':
        '显示全部',
    'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.':
        '重置这一行的所有筛选——再次显示全部录像或片段。排序和视图保持不变。',
    'Die Kachel davor abspielen.':
        '播放上一个。',
    'Die nächste Kachel abspielen.':
        '播放下一个。',
    'Schliesst den Spieler.':
        '关闭播放器。',
    'Kein Vorschaubild':
        '没有预览图',
    'Bild wird erstellt …':
        '正在生成图片 …',
    'Vorschaubild folgt nach der Runde':
        '预览图将在本局结束后生成',
    'Einrichtung fortsetzen':
        '继续设置',
    'Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast.':
        '回到设置向导，停在你离开的那一步。',
    'Zum vorherigen / nächsten Schnitt':
        '跳到上一个 / 下一个剪辑点',
    'Klicken klappt diesen Abschnitt ein oder aus.':
        '点击折叠或展开此部分。',
    'Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 oder -2 (relativ). Esc bricht ab.':
        '点击并输入时间，按 Enter 跳转 – 例如 1:23.5、83、+5 或 -2（相对）。Esc 取消。',
    '„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.':
        '“{text}”不是时间 – 例如 1:23.5、83 或 +5。',
    # 1.57.111
    "Timer":
        "计时器",
    "TIMER":
        "计时器",
    "Timer {n}":
        "计时器 {n}",
    "Countdowns per Hotkey":
        "按热键倒计时",
    "Dunkle Fläche hinter den Timern":
        "计时器后的深色背景",
    "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.":
        "计时器后面一块圆角的半透明深色背景。",
    "Eigener Timer":
        "自定义计时器",
    "Sekunden":
        "秒",
    "Timer 1 starten":
        "启动计时器 1",
    "Timer 2 starten":
        "启动计时器 2",
    "Timer 3 starten":
        "启动计时器 3",
    "Timer 4 starten":
        "启动计时器 4",
    "Timer zurücksetzen":
        "重置计时器",
    "Ton, wenn ein Timer abgelaufen ist":
        "计时器结束时播放提示音",
    "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.":
        "计时器到 0:00 时播放 Windows 提示音——仅在本机，不向游戏发送任何内容。",
    "UNHOOK":
        "解救",
    "Unhook-Schutz (alle Survivor)":
        "解救保护（所有幸存者）",
    "Chase starten/stoppen":
        "开始/停止追逐计时",
    "Chase zurücksetzen":
        "重置追逐计时",
    "Chase: andere Seite":
        "追逐：换另一方",
    "GEGNER":
        "对手",
    "ICH":
        "我",
    "{n} Chases · längste {time}":
        "{n} 次追逐 · 最长 {time}",
    "Ø Chase":
        "平均追逐",
    "Beste Serie mit einem Killer":
        "单个杀手最佳连胜",
    "Letzte Runde ({map}) als Niederlage gezählt.":
        "上一局（{map}）记为失败。",
    "Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.":
        "已记录到上一局（{map}）。但刷分对局和自定义对局不计入任何连胜。",
    "Letzte Runde ({map}) als Sieg gezählt.":
        "上一局（{map}）记为胜利。",
    "Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende.":
        "还没有保存的对局——胜负要在对局结束后才计入。",
    "Runde gewonnen":
        "本局胜利",
    "Runde verloren":
        "本局失败",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "该杀手或幸存者的连胜（3 杀起算胜利）",
    "Sieg-Serie (Killer)":
        "连胜（杀手）",
    "Sieg-Serie {n}":
        "连胜 {n}",
    "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.":
        "在计时器下方显示本局杀手或幸存者的当前连胜和纪录——来自统计页数据，缺少时来自你的热键“本局胜利/失败”。",
    "{n} × SIEG":
        "{n} × 胜",
    "{who}: Serie {n} · Rekord {best}":
        "{who}：连胜 {n} · 纪录 {best}",
    "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen.":
        "名称须与 OBS 中完全一致。只在这两个场景之间切换——如果 OBS 当前显示的是其他场景（如暂停场景），则保持不变。未开启录制时也可使用。",
    "OBS-Szene mit dem Spiel wechseln":
        "OBS 场景随游戏切换",
    "OBS-Szene nicht gewechselt: {error}":
        "未切换 OBS 场景：{error}",
    "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen den beiden Szenen, die du hier nennst.":
        "对局开始时把 OBS 切到你的对局场景，结束后切回大厅场景——只在你在此填写的两个场景之间切换。",
    "Szene Lobby/Menü":
        "大厅/菜单场景",
    "Szene im Match":
        "对局中场景",
    "Gewürfelt – {text}":
        "随机结果 – {text}",
    "Killer würfeln":
        "随机杀手",
    "Killer-Perks":
        "杀手技能",
    "Killer-Perks würfeln":
        "随机杀手技能",
    "Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.":
        "杀手轮次：还剩 {n}/{total}——每个各出一次，然后重新开始。",
    "Noch nichts gewürfelt.":
        "尚未随机。",
    "Survivor-Perks":
        "幸存者技能",
    "Survivor-Perks würfeln":
        "随机幸存者技能",
    "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im Spiel wird nichts gewählt.":
        "随机选一个杀手——全部出过之前不会重复。仅在此显示，不会在游戏中选择任何东西。",
    "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.":
        "从游戏的全部技能中随机选四个杀手技能。",
    "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.":
        "从游戏的全部技能中随机选四个幸存者技能。",
    "Würfeln":
        "随机",
    "HAKEN":
        "挂钩",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "在卡片中显示逃生者的挂钩阶段（杀手时）",
    "Unhook-Timer beim Abhängen automatisch starten":
        "有人被救下钩时自动开始救人计时器",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "有人倒地时自动停止追逐计时",
    "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse.":
        "为此，Fog Scout 会在对局中读取画面左侧的 DBD 逃生者列表：只读取该列表的屏幕像素（图标和竖线，不读名字），不读取游戏本身的任何内容。连续两次读取相同才算变化，也就是大约一秒后。适用于 DBD 的默认 HUD 大小。",
    "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen in DBDs Survivor-Liste.":
        "作为杀手时显示一行，列出每位逃生者的挂钩阶段（0、1、2；x = 死亡），根据 DBD 逃生者列表中的竖线读取。",
    "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs Survivor-Liste, etwa eine Sekunde später.":
        "一旦有逃生者被救下钩，就开始所有设为“救人保护”的计时器位——根据 DBD 逃生者列表识别，大约晚一秒。",
    "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der Hotkey „Chase starten/stoppen“.":
        "一旦 DBD 逃生者列表中有逃生者倒地，就停止正在运行的 1v1 追逐计时——与热键“开始/停止追逐”相同。",
    "1v1":
        "1v1",
    "Chase-Uhr mit Spielstand":
        "带比分的追逐计时",
    "Oben in der Mitte":
        "顶部居中",
    "SCORE":
        "比分",
    "Namen":
        "名字",
    "1v1-Anzeigetafel im Spiel zeigen":
        "在游戏中显示 1v1 记分牌",
    "Anzeigetafel":
        "记分牌",
    "Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein.":
        "已关闭——上方的开关（或叠加层列表中的“1v1”）可开启追逐计时。",
    "Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel":
        "1v1 追逐计时——时间、比分和游戏中的记分牌",
    "Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.":
        "留空 = “我”和“对手”。每个名字最多 12 个字符。",
    "Namen, Spielstand, Hotkeys und das automatische Stoppen stehen auf der Seite „1v1“ links in der Navigation.":
        "名字、比分、热键和自动停止都在左侧导航的“1v1”页面。",
    "Platz und Grösse im Overlay …":
        "叠加层中的位置和大小 …",
    "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.":
        "在游戏画面顶部显示 1v1 记分牌，并启用追逐计时及其热键。",
    "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.":
        "打开叠加层页面并选中“1v1”元素——位置、大小和不透明度在那里设置。",
    "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.":
        "开始或停止被标记一方的追逐——与热键相同。",
    "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.":
        "把计时交给另一方；正在进行的追逐会先停止。",
    "Setzt beide Zeiten und den Spielstand auf null.":
        "把双方时间和比分清零。",
    "Timer im Spiel":
        "游戏中的计时器",
    "1v1-Anzeigetafel":
        "1v1 记分牌",
    "Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten":
        "救人保护和技能的倒计时——开始、重置、按键",
    "Countdowns":
        "倒计时",
    "Timer-Karte im Spiel zeigen":
        "在游戏中显示计时器卡片",
    "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein.":
        "已关闭——上方的开关（或叠加层列表中的“计时器”）可开启计时器。",
    "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.":
        "在游戏中显示计时器卡片，并启用计时器热键。",
    "Startet diesen Timer (neu) – wie sein Hotkey.":
        "（重新）开始这个计时器——与它的热键相同。",
    "Setzt alle Timer zurück – wie der Hotkey.":
        "重置所有计时器——与热键相同。",
    "Automatik":
        "自动",
    "Erkennung und Aufnahme":
        "识别与录制",
    "Im Spiel sichtbar":
        "游戏中可见",
    "Was jeder Timer zählt, die Tasten, der Ton und das automatische Starten stehen auf der Seite „Timer“ links in der Navigation.":
        "每个计时器计什么、按键、提示音和自动启动都在左侧导航的“计时器”页面。",
    "Platz und Aussehen im Overlay …":
        "叠加层中的位置和外观 …",
    "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.":
        "打开叠加层页面并选中“计时器”元素——卡片的位置、大小、不透明度和外观在那里设置。",
    "WIN":
        "胜",
    "LOSE":
        "负",
    "W":
        "胜",
    "L":
        "负",
    "Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30":
        "局尚未同步——页面只显示最近 30 局",
    "Abgleichen …":
        "同步 …",
    "Abgleichen":
        "同步",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "有许多对局尚未从统计页面同步时提醒",
    "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden dazugekommen sind. Nur mit eingerichteten Match-Daten.":
        "统计页面只显示最近 30 场比赛——更早的之后会永久丢失。关闭 DBD 约 15 秒后，如果自上次同步以来新增了 20 局或更多，Fog Scout 会提醒一次。仅在已设置比赛数据时。",
    "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich nie – dann erst nach dem Spiel.":
        "在浏览器中打开统计页面；用户脚本会保存比赛。DBD 运行时绝不打开——只在游戏结束后。",
    "{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite öffnen (Übersicht → „Abgleichen …“).":
        "自上次同步以来的 {n} 局在这里仍然缺失——游戏结束后打开统计页面（概览 →“同步 …”）。",
    "{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht „Abgleichen …“ klicken, damit das Userscript sie speichert.":
        "统计页面上还缺 {n} 局——它只显示最近 30 局。在概览中点击“同步 …”，让用户脚本保存它们。",
    "Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet wird“ einschalten.":
        "Dead by Daylight 运行时统计页面绝不会打开。游戏结束后再点击一次“同步 …”——或在 设置 → 比赛数据 中开启“关闭 DBD 时打开统计页面”。",
    "Ergebnis von Hand:":
        "手动结果：",
    "Gewonnen":
        "胜",
    "Verloren":
        "负",
    "Als gewonnen zählen":
        "计为胜",
    "Als verloren zählen":
        "计为负",
    "{n} Runden als gewonnen gezählt.":
        "{n} 局计为胜。",
    "{n} Runden als verloren gezählt.":
        "{n} 局计为负。",
    "{n} Runden ohne eigenes Ergebnis.":
        "{n} 局没有自定结果。",
    "Sieg (von Hand)":
        "胜（手动）",
    "Niederlage (von Hand)":
        "负（手动）",
    "{result} (laut Liste)":
        "{result}（据列表）",
    "Als Farming-Gegner":
        "设为刷分对手",
    "Nicht mehr Farming-Gegner":
        "不再是刷分对手",
    "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "在统计页面没有结果时，将标记的对局计为胜——用于连胜和“今天”。再次点击可撤销。",
    "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "在统计页面没有结果时，将标记的对局计为负——用于连胜和“今天”。再次点击可撤销。",
    "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.":
        "用默认视频播放器播放所标记对局的录像。",
    "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.":
        "在“对局”选项卡中显示此片段所属对局的录像。",
    "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die Aufnahmen bleiben, wo sie sind.":
        "与所标记角色的每一局都计为刷分对局——包括更早的。录像保留在原处。",
    "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen wieder normal, ausser sie sind aus einem anderen Grund Farming.":
        "所标记的角色不再算作刷分对手；他们的对局重新计为普通对局，除非因其他原因属于刷分。",
    "Schon ausprobiert?":
        "试过了吗？",
    "Ansehen":
        "查看",
    "Keine Tipps mehr":
        "不再提示",
    "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.":
        "打开开启和设置此功能的位置。",
    "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.":
        "不再介绍此功能——接下来显示下一个。",
    "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.":
        "“试过了吗？”卡片不再出现。所有功能都留在原处。",
    "Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, ohne dass Fog Scout eine Taste drückt.":
        "在 HUD 中每位其他幸存者的行旁显示其技能、道具和配件——从暂停菜单读取，Fog Scout 不会按任何键。",
    "Timer und Haken-Stufen":
        "计时器和挂钩阶段",
    "Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst und als Killer stehen die Haken-Stufen jedes Survivors darunter.":
        "为 Decisive Strike、Borrowed Time 等提供四个倒计时；可选择让解救计时器自动开始，作为杀手时下方会显示每位幸存者的挂钩阶段。",
    "Jede Runde aufnehmen":
        "录制每一局",
    "Diagramme im Spiel":
        "游戏内图表",
    "Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt.":
        "像足球比赛一样的追逐计时：你的时间对比对手的时间，用按键开始和切换。",
    "Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips.":
        "显示当前按下了哪些按键、鼠标键或手柄键——也可用于录像和片段。",
    "Notizen je Map und Killer":
        "按地图和杀手记笔记",
    "Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map erkannt ist.":
        "关于地图或杀手的几行文字，一旦识别出地图就会在游戏中显示在地图下方。",
    "Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus.":
        "Ctrl+F 可查找页面、设置、地图和你最近的对局——并直接执行命令。",
    "Map {share} ({right} von {n})":
        "地图 {share}（{n} 中 {right}）",
    "Rolle {share} ({right} von {n})":
        "角色 {share}（{n} 中 {right}）",
    "Killer {share} ({right} von {n})":
        "杀手 {share}（{n} 中 {right}）",
    "Richtig erkannt laut Seite: {list}":
        "按页面核对识别正确：{list}",
    "Rundenergebnis aus der Survivor-Liste mitschreiben":
        "根据幸存者列表记录对局结果",
    "alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die Stats-Seite es liefert":
        "每 2 秒查看一次左侧列表；在统计页面给出结果之前，在“最近对局”中显示结果",
    "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der Liste, nie Namen.":
        "对局结束时，Fog Scout 会根据左侧列表记下哪些幸存者死亡或逃脱，并在统计页面给出结果之前，据此在“最近对局”和连胜记录中显示对局结果（“据列表”）——统计页面始终优先。“复制诊断”会对比两者。只读取列表的像素，从不读取名字。",
    "Haken":
        "挂钩",
    "abgehängt":
        "被救下",
    "am Boden":
        "倒地",
    "Treffer":
        "命中",
    "tot/entkommen":
        "死亡/逃脱",
    "Chase-Ende":
        "追逐结束",
    "Spielereignis":
        "游戏事件",
    "N / Shift+N":
        "N / Shift+N",
    "Zum nächsten / vorigen Spielereignis (Haken, Down …)":
        "跳到下一个 / 上一个游戏事件（挂钩、倒地……）",
    "Alle Spielereignisse":
        "所有游戏事件",
    "Welche Spielereignisse die Zeitleiste zeigt und N / Shift+N anspringen.":
        "时间轴显示哪些游戏事件，以及 N / Shift+N 跳转到哪些。",
    "Beste Serie":
        "最佳连胜",
    "Aktuelle Serie":
        "当前连胜",
    "Anzeigen auf":
        "显示位置",
    "Beim Spiel":
        "跟随游戏",
    "Bildschirm 1":
        "屏幕 1",
    "Bildschirm 2":
        "屏幕 2",
    "Bildschirm 3":
        "屏幕 3",
    "Bildschirm 4":
        "屏幕 4",
    "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel.":
        "屏幕：在另一块屏幕上放大显示地图、计时器和信息行，而不是显示在游戏中（从左边数起；如果 DBD 本身在那块屏幕上运行或该屏幕不存在，地图会留在游戏旁边）。独立窗口：所有元素显示在一个可以移动和调整大小的普通窗口中，此时游戏中不再显示任何内容；关闭该窗口后，叠加层会回到游戏旁边。",
    "Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel.":
        "叠加层位于独立窗口：地图和所有元素现在显示在那里，而不是游戏中。",
    "Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel.":
        "独立的叠加层窗口已关闭，叠加层回到游戏旁边。",
    "Eigenes Fenster (alle Elemente)":
        "独立窗口（所有元素）",
    'Für 1920×1080 (Full HD)':
        '适用于 1920×1080（全高清）',
    'Für 2560×1440 (2K)':
        '适用于 2560×1440（2K）',
    'Für 3440×1440 (Ultrawide)':
        '适用于 3440×1440（超宽屏）',
    'Für 3840×2160 (4K)':
        '适用于 3840×2160（4K）',
    'Neue Auflösung: passende Vorlage nehmen':
        '新分辨率：使用匹配的预设',
    'Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete Grösse wird nie überschrieben.':
        '当 DBD 首次以另一类窗口运行（16:9 而非超宽屏、1080p、2K 或 4K）时，该尺寸会从匹配的预设“适用于 …”开始，而不是沿用之前尺寸的布局。已设置好的尺寸绝不会被覆盖。',
    'DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.':
        'DBD 窗口 {size}：已应用此分辨率的预设“{name}”。',
    'Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon erledigt ist.':
        '打开一个窗口，一步步带你完成此连接，并显示哪些已完成。',
    'Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.':
        '复制需要填入 Spotify 控制台“Redirect URIs”的地址。',
    'Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den Einstellungen – dort steht alles, was sie kann.':
        '关闭此窗口并跳到设置中此连接的方框——它能做的一切都在那里。',
    '{name} verbinden':
        '连接 {name}',
    'Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, während du im Browser bist.':
        '一步一步来：右侧显示已完成的内容。你在浏览器中操作时，此窗口可以保持打开。',
    'erledigt':
        '已完成',
    'offen':
        '未完成',
    'Redirect-URI kopieren':
        '复制 Redirect URI',
    'Redirect-URI kopiert.':
        'Redirect URI 已复制。',
    'Alle Einstellungen zeigen':
        '显示全部设置',
    'Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei „Redirect URIs“ genau die Adresse unten eintragen.':
        '在开发者控制台选择“Create app”：名称随意，API 选“Web API”，并在“Redirect URIs”中准确填入下面的地址。',
    'Die „Client ID“ der App kopieren und hier einfügen.':
        '复制该应用的“Client ID”并粘贴到这里。',
    'Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe.':
        '连接 Spotify——浏览器会询问一次授权。',
    'Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt.':
        '开启：音乐卡片随后会显示接下来播放的内容。',
    'In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.':
        '在 Google Cloud Console 中创建项目并启用“YouTube Data API v3”。',
    'Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei herunterladen und hier laden.':
        '在“凭据”下创建类型为“桌面应用”的 OAuth 客户端，下载 JSON 文件并在此加载。',
    'Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab.':
        '在“目标对象”下发布应用——否则登录每 7 天过期一次。',
    'Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe.':
        '连接 YouTube——浏览器会询问一次授权。',
    'Einschalten: neue Clips werden dann von selbst hochgeladen.':
        '开启：新的片段随后会自动上传。',
    'In der {ki_site} einen API-Key anlegen und kopieren.':
        '在 {ki_site} 中创建 API 密钥并复制。',
    'Den Key hier einfügen und prüfen.':
        '把密钥粘贴到这里并检查。',
    'Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen darf – jedes Häkchen ist eine eigene Stelle.':
        '点击下方的“显示全部设置”，在“{ki}”方框中勾选允许 {ki} 帮忙的地方——每个勾选对应一处。',
    '{done} von {total} Schritten erledigt':
        '已完成 {done}/{total} 步',
    'Alle Schritte erledigt.':
        '所有步骤已完成。',
    'Unter dem Namen der neuen Datei steht eine Verknüpfung.':
        '新文件的名称处已有一个链接。',
    'die Datei ist nicht mehr die, die eingereiht wurde':
        '该文件已不是加入队列时的那个文件',
    'der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen':
        '该片段可能未被剪出 – 请查看后手动重新加入队列',
    'die Datei ist inzwischen eine andere':
        '该文件现在已是另一个文件',
    'die Datei liegt nicht im Aufnahmeordner':
        '该文件不在录像文件夹中',
    'OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende':
        'OBS 现在正在录制其他内容 – 未做更改，本程序的录制已经结束',
    'Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. Später noch einmal versuchen.':
        '历史记录当前被占用 – 未（完全）删除。请稍后再试。',
    'Die Kopie in {folder}/ konnte nicht angelegt werden.':
        '无法在 {folder}/ 中创建副本。',
    'Die Einstellungen konnten nicht gespeichert werden – nichts geändert.':
        '无法保存设置 – 未做任何更改。',
    'Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.':
        '录像索引当前被锁定 – {file} 会尽快登记。',
    'Mehr als {n} Untertitel gehen nicht.':
        '最多只能有 {n} 条字幕。',
    'Der gelesene Text ist zu lang.':
        '读取的文本太长。',
    'Diese Map hat schon {n} eigene Zuordnungen.':
        '此地图已有 {n} 个自定义对应。',
    'Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden nicht aufgenommen.':
        '无法读取录制磁盘 – 请重新连接磁盘。在此之前不会录制对局。',
    'Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen.':
        '录制磁盘快满了 – 不会录制对局。',
    '{n} Runden in Folge wurden nicht aufgenommen: {why}':
        '连续 {n} 局未录制：{why}',
    'Die Runde wurde nicht aufgenommen: {why}':
        '本局未录制：{why}',
    'Aufnahme-Laufwerk nicht lesbar':
        '无法读取录制磁盘',
    'Aufnahme-Laufwerk fast voll':
        '录制磁盘快满了',
    'OBS hat die Aufnahme nicht gestartet':
        'OBS 没有开始录制',
    'OBS hat die Aufnahme vor dem Rundenende beendet':
        'OBS 在对局结束前停止了录制',
    'OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles.':
        'OBS 已停止录制 – 本局的剩余部分或全部缺失。',
    'Aufnahme-Laufwerk nicht lesbar – nichts gestartet':
        '无法读取录制磁盘 – 未开始录制',
    'Runde nicht aufgenommen':
        '对局未录制',
    'Platte nicht lesbar':
        '无法读取磁盘',
    '{n} Runden fehlen':
        '缺少 {n} 局',
    'letzte Runde fehlt':
        '缺少上一局',
    '{n} nicht aufgenommen':
        '{n} 局未录制',
    'Du':
        '你',
    'Erster Treffer':
        '首次命中',
    'Erster Down':
        '首次倒地',
    'Erster Haken':
        '首次挂钩',
    '{n} erkannt':
        '识别到 {n} 次',
    'Chase-Uhr':
        '追逐计时',
    'Rundenbericht':
        '对局报告',
    'Von dieser Runde sind nur die Punkte bekannt.':
        '此对局只有分数记录。',
    '‹ Ältere Runde':
        '‹ 较早的对局',
    'Neuere Runde ›':
        '较新的对局 ›',
    'In dieser Auswahl ist keine Runde mit Verlauf.':
        '当前筛选中没有带时间线的对局。',
    'Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.':
        '点击时间线或双击某一行即可跳转到录像中的对应位置。',
    'Zeit':
        '时间',
    'Ereignis':
        '事件',
    'Wer':
        '谁',
    'Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung.':
        '录像中找不到这一时刻，将从头打开。',
    'Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr Punkte.':
        'Fog Scout 在对局中从幸存者列表读取事件，从右上角的提示读取分数。未识别到的内容不会显示；没有录像时，时间误差约为 2 秒。刷分对局以及 1.57.145 版本之前的对局没有时间线。红色条表示挂在钩上的时间，线条越高分数越多。',
    'Verlauf der Runde':
        '对局过程',
    'Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein Klick springt in die Aufnahme.':
        '在时间线上显示对局：命中、倒地、挂钩、救援和分数。点击即可跳转到录像中的对应位置。',
    'Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.':
        '显示当前筛选中上一局带时间线的对局。',
    'Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.':
        '显示当前筛选中下一局带时间线的对局。',
    'Zeitfenster':
        '时间范围',
    'Suche läuft …':
        '正在搜索 …',
    'Szenen: {n} · Aufnahmen: {k}':
        '场景：{n} · 录像：{k}',
    '{n} durchsucht':
        '已搜索 {n} 个',
    'mindestens {n}×':
        '至少 {n} 次',
    'innerhalb {n} s':
        '{n} 秒内',
    'Szene ansehen':
        '观看场景',
    'Stelle':
        '位置',
    'Szene':
        '场景',
    'Suche fehlgeschlagen – Details in fogscout.log':
        '搜索失败 – 详情见 fogscout.log',
    '{n}× {what} in {s} s':
        '{s} 秒内 {what} {n} 次',
    'die neuesten {n} gezeigt':
        '显示最新的 {n} 个',
    '{n} ohne Ereignisse':
        '{n} 个没有事件',
    'Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 haben keine Ereignisse. Die Suche erstellt keine Clips.':
        '搜索的是 Fog Scout 在录制期间从幸存者列表读取的事件。当时未识别到的内容无法找到。所有幸存者合并计算。1.57.135 版本之前的录像没有事件。搜索不会创建剪辑。',
    'Szenen':
        '场景',
    'Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.':
        '从所选场景前几秒处打开录像。',
    'Im Video zeigen:':
        '在视频中显示：',
    'Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.':
        '关闭：该元素只在游戏中可见，不会出现在录像中。立即生效，录制期间也是如此。绘制在地图内的信息属于地图。',
    'In dieser Auswahl ist keine Killer-Runde mit Verlauf.':
        '当前筛选中没有带时间线的杀手对局。',
    'Deine letzten {n} Runden (davor): {times}':
        '你最近的 {n} 局（之前）：{times}',
    'Median, {n} Runden · meist {low}–{high}':
        '中位数，{n} 局 · 多为 {low}–{high}',
    'Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.':
        '少于 {n} 局的杀手和地图不在表格中。',
    'Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version 1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die fragliche Zeit nicht mit.':
        '从地图横幅开始计时，仅统计带时间线的普通杀手对局（自 1.57.145 版本起）。中位数表示一半对局更快，另一半更慢，个别特别长的对局不会造成偏差。如果 Fog Scout 在某局中漏掉了什么（挂钩之前没有倒地），存疑的时间不计入。',
    'Aus der YouTube-Warteschlange nehmen':
        '从 YouTube 队列中移除',
    'YouTube: aus der Warteschlange genommen – {file}':
        'YouTube：已从队列中移除 – {file}',
    'Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die Dateien in einen normalen Ordner an dieser Stelle legen.':
        '数据文件夹 {folder} 是指向另一个文件夹的链接。Fog Scout 以管理员权限运行，因此不会写入其中。\n\n请删除该链接，并将文件放入该位置的普通文件夹中。',
    'Die alte Autostart-Aufgabe entfernt nur das Setup oder ein Administrator.':
        '旧的自启动任务只能由安装程序或管理员删除。',
    'Festlegen, in welchen Regionen DBD Matches sucht':
        '选择 DBD 在哪些区域寻找比赛',
    'Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.':
        '前往“服务器”页面：选择 DBD 在哪些区域寻找比赛。',
    'PC und Server':
        '电脑与服务器',
    'Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den Spielserver nicht mehr.':
        '区域和延迟来自较早的对局——自 1.57.196 版本起，Fog Scout 不再测量游戏服务器。',
    'Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte.':
        '快捷方式已创建——Fog Scout 启动时不需要管理员权限。',
    'alle erlaubt':
        '全部允许',
    '{free} von {total} erlaubt':
        '允许 {free}/{total}',
    'Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl.':
        '此筛选中没有带 Ping 或中断记录且有统计页面结果的对局。',
    'Installiert wird nie, solange DBD läuft. „Automatisch“ startet das nicht signierte Setup von selbst – nur Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus demselben Release: Sie erkennt beschädigte Downloads, kein übernommenes Projekt.':
        'DBD 运行时绝不安装。“自动安装”会自行启动未签名的安装程序，只有 Windows 仍会请求管理员权限。校验和（SHA-256）来自同一个发布版本：它能发现损坏的下载，但无法发现项目被他人接管。',
    'Startet das Programm bei der Anmeldung im Infobereich.':
        '登录时在通知区域启动程序。',
    'Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.':
        'DBD 启动且无法连接 OBS 时，程序会启动一次 OBS，并最小化到通知区域，前提是没有打开任何 OBS 窗口。DBD 关闭时 OBS 保持打开。',
    'Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. Ergebnis laut Stats-Seite.':
        'Ping = 本局中到服务器区域的中位数，中断 = 从游戏服务器接收的间隙——两者仅存在于 1.57.195 及更早版本的对局中。结果来自统计页面。',
    'Höchstens {n} auf einmal. Die Werte kommen aus dem, was Fog Scout ohnehin misst (Systemwerte, deine Runden und Match-Daten, Punkte, Bloodpoints) – nichts Neues aus dem Spiel, nichts wird gesendet. Zu sehen, solange die Karte zu sehen ist; FPS nur mit HWiNFO.':
        '最多同时 {n} 个。数值来自 Fog Scout 本来就会测量的内容（系统数值、你的对局与比赛数据、分数、血点）——不从游戏读取新内容，也不发送任何东西。地图显示时可见；FPS 仅在有 HWiNFO 时。',
    'Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …':
        '黑边中最多六个小图表：分数、今日击杀、最近十局、FPS ……',
    '{k} als Killer · {s} als Survivor': '{k} 局杀手 · {s} 局幸存者',
    '{n} Runden · {four}× 4K': '{n} 局 · {four}× 4K',
    'noch kein Ergebnis': '暂无结果',
    'Killer auf dieser Map': '此地图上的杀手',
    'Noch keine Runde auf dieser Map gespielt.': '尚未在此地图上进行过对局。',
    'zuletzt am {date}': '最近 {date}',
    'Carbon – am genauesten, fast dreimal so teuer wie Helium':
        'Carbon – 最准确，价格接近 Helium 的三倍',
    'Helium – empfohlen':
        'Helium – 推荐',
    'Flash-Lite – am günstigsten':
        'Flash-Lite – 最便宜',
    '{ki}: Das sieht nicht wie ein API-Key aus.':
        '{ki}：这看起来不像 API 密钥。',
    'Abrechnung ist aktiv, ich bin 18 oder älter':
        '结算已启用，且我已年满 18 岁',
    'Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        '仅限付费 API 密钥：密钥必须属于已启用结算的 Google 项目，且你必须年满 18 岁。Fog Scout 无法检查结算是否已启用。你在此框中勾选的内容将发送给 {company}（{host}）：你的问题和要求、以数字表示的剪辑和统计数值，以及在你允许图片的地方发送可能显示玩家名称的图片。仅在你点击时发送，使用你自己的 API 密钥，费用由你承担。',
    # FSC-0016: the choice of the AI service
    'Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.':
        'Gemini 仅限付费 API 密钥（已启用结算的 Google 项目），且须年满 18 岁。',
    'KI-Dienst':
        'AI 服务',
    'Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine Kosten.':
        '适用于此框中的所有功能。每项服务都有各自的 API 密钥、模型和费用。',
    '{name} benutzen?':
        '使用 {name}？',
    'Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        '你在此框中勾选的内容将发送给 {company}（{host}）：你的问题和要求、以数字表示的剪辑和统计数值，以及在你允许图片的地方发送可能显示玩家名称的图片。仅在你点击时发送，使用你自己的 API 密钥，费用由你承担。',
    'Einverstanden':
        '同意',
    'Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, bis du ihn dort widerrufst.':
        '删除已保存的 {ki} API 密钥？在你到服务商处撤销之前，它在那里仍然有效。',
    '{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen.':
        '{ki}：没有价格相同或更低的可用模型，已停止，以免使用更贵的模型。可在“设置 → 连接”中选择其他模型。',
    '{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → Verbindungen „Key prüfen“ klicken.':
        '{ki}：请先确认问题和图片发送到哪里，在“设置 → 连接”中点击“检查密钥”。',
    'Astra – am genauesten, viermal so teuer wie Sol':
        'Astra – 最准确，价格是 Sol 的四倍',
    'Sol – empfohlen':
        'Sol – 推荐',
    'Terra – halber Preis von Sol':
        'Terra – 价格是 Sol 的一半',
    'Luna – am günstigsten':
        'Luna – 最便宜',
    '{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste gefragt.':
        '{ki}：多个模型已不可用，请再试一次，届时会询问下一个模型。',
    'Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert wird. Speichern lässt Fog Scout nie zu.':
        'Google 未接受“不存储”，已停止，以免在那里存储任何内容。Fog Scout 绝不允许存储。',
    'Neustart nötig':
        '需要重启',
    'nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden':
        '未保存 – 无法写入设置，该密钥仅在退出前有效',
    'Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der neue Key bleibt.':
        '之前删除的密钥可能仍在此电脑的文件中 – 点击“删除密钥”会再试一次，新密钥会保留。',
    'Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast.':
        '这里是另一幅画面：{ki} 的回答只适用于你询问的那一幅。',
    'Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie nicht.':
        '注意：“保存时应用”已关闭 – 检查时打码框是生效的，但导出不会遮挡这些位置。',
    'Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export ist die Stelle ausserhalb ihrer Zeit zu sehen.':
        '注意：有 {n} 个打码框并非在整个剪辑中都有效 – 检查时始终遮挡，但导出中在其时间之外可以看到该位置。',
    'KI-Karte nach dem Ersetzen der Einstellungen':
        '替换设置后的 AI 卡片',
    'Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.':
        '不含对价格未知模型的请求：本次会话 {n} 次，本月 {m} 次。',
    '{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten.':
        '{ki}：设置已被替换，请先重新启动 Fog Scout。',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch einmal fragen.':
        '在此期间 AI 服务、密钥或许可已更改，此结果不再有效。请重新提问。',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch einmal fragen.':
        '在此期间 AI 服务、密钥或许可已更改，未使用任何内容。请重新提问。',
    '{model} – Preis unbekannt':
        '{model} – 价格未知',
    'Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter „Modell“ selbst wählen.':
        '更新的模型：{model}（价格未知，不会自动使用）。你可以在“模型”中自行选择。',
    'unbekannt':
        '未知',
    'Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der {ki_site}.':
        '费用：未知。Fog Scout 不知道 {model} 的价格。账单在 {ki_site} 中。',
    'Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.':
        '不含向价格未知的模型发送的 {n} 次请求。',
    '{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.':
        '{ki}：密钥已在此处删除，但设置无法保存，它可能仍在此电脑的文件中。请再次点击“删除密钥”。',
    "Nicht gespeichert – der bisherige Key gilt weiter.":
        "未保存，原来的密钥仍然有效。",
    # FSC-0012: back and forward between the pages
    'Vorwärts':
        '前进',
    'Seite zurück':
        '后退一页',
    'Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).':
        '返回之前的页面和区域（Alt+← 或鼠标的后退键）。',
    'Seite vor':
        '前进一页',
    'Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).':
        '后退之后再次前进（Alt+→ 或鼠标的前进键）。',
    # FSC-0045
    'Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe jede Zeichnung vor dem Export.':
        '此项目包含缩放和绘图。旧版本在这种情况下显示的绘图位置有误。请在导出前检查每个绘图。',
    'Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.':
        '这些建议属于 {file}，只有在显示该录像的画面时才能采用。',
    'Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe jeden Kasten vor dem Export.':
        '此项目包含缩放和打码框。旧版本在这种情况下显示的打码框位置有误。请在导出前检查每个打码框。',
    'Erneut auf YouTube hochladen …':
        '重新上传到 YouTube …',
    'Erneut auf YouTube hochladen':
        '重新上传到 YouTube',
    'Hochladen':
        '上传',
    '{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.':
        '再次上传 {file}？\n\n如果旧视频还在，它会保留在 YouTube 上。这次上传计入每日上限。完成后，这里的链接会指向新视频。',
    'Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton hochladen“ so, wie sie jetzt sind.':
        '只要还有 YouTube 上传在等待，即时片段的声音选择和“仅上传可听到的声音”就保持现在的设置。',
    'Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch':
        '队列未保存（{error}）– 保存成功之前不会上传任何内容',
    'Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch':
        '队列无法读取（{error}）– 读取成功之前不会上传任何内容',
    'YouTube: {why}':
        'YouTube：{why}',
    'YouTube nimmt keine Daten mehr an':
        'YouTube 不再接收数据',
    'YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen':
        'YouTube：有一个视频可能已经上传 – 请到 YouTube 上查看',
    'wartet auf deine Antwort':
        '等待你的回答',
    'YouTube bestätigt den Upload nicht':
        'YouTube 未确认上传',
    'die Datei ist gerade nicht lesbar':
        '文件目前无法读取',
    'der Aufnahme-Index ist gerade nicht lesbar':
        '录像索引目前无法读取',
    'wartet auf den YouTube-Upload oder ist in einem Editor offen':
        '正在等待上传到 YouTube，或已在编辑器中打开',
    'die Warteschlange ist gerade nicht lesbar':
        '队列目前无法读取',
    'Tageskontingent aufgebraucht':
        '每日配额已用完',
    'YouTube: nicht herausgenommen – {file}: {why}':
        'YouTube：未从队列中移除 – {file}：{why}',
    'YouTube: nicht eingereiht – {file}: {why}':
        'YouTube：未加入队列 – {file}：{why}',
    'Wartende YouTube-Uploads':
        '等待中的 YouTube 上传',
    'Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen gewählt ist. „Nicht hochladen“ nimmt sie aus der Warteschlange, die Dateien bleiben.':
        '还有以前的上传在等待（{n}）：\n\n{files}\n\n要把它们上传到 YouTube 吗？在你回答之前都不会上传。声音以设置中当前的选择为准。“不上传”会将它们移出队列，文件会保留。',
    '… und {n} weitere':
        '……以及另外 {n} 个',
    'Nicht hochladen':
        '不上传',
    'YouTube: {n} Uploads von früher aus der Warteschlange genommen.':
        'YouTube：已将 {n} 个以前的上传移出队列。',
    'YouTube: {n} Uploads von früher freigegeben.':
        'YouTube：已允许 {n} 个以前的上传。',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.':
        'YouTube：此更改尚未保存。如果 Fog Scout 在保存前退出，{file} 将不会上传。',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start wieder in der Warteschlange.':
        'YouTube：此更改尚未保存。如果 Fog Scout 在保存前退出，下次启动时 {file} 会重新出现在队列中。',
    'YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als {file} daneben.':
        'YouTube：上传队列无法读取，现从空队列开始。旧文件以 {file} 的名称保存在旁边。',
    'YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout das Video nicht noch einmal hoch.':
        'YouTube：{file} 可能已经上传 – 请到 YouTube 上查看。Fog Scout 不会自行再次上传该视频。',
    'YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob ihre Uploads hochgehen.':
        'YouTube：无法清空队列。下次启动时，Fog Scout 会询问是否上传其中的内容。',
    'In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.':
        '{files} 的声音无法分离。已关闭，但在其中可能仍会听到：{sources}。',
    'Trotzdem exportieren':
        '仍然导出',
    'Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.':
        '只有一条音轨：这里也包含你平时关闭的{source}。',
    'Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.':
        '{files} 中没有单独的音轨，因此片段里不会有来自该录像的：{sources}。',
    '{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, auch was für diesen Clip ausgeschaltet war.':
        '{files} 是静音的，因为无法可靠地分离声音。导出时会重新听到声音，包括为此片段关闭的来源。',
    'Ohne diesen Ton exportieren':
        '不带此声音导出',
    'Exportiert den Clip, die genannten Quellen fehlen darin.':
        '导出片段，其中不包含所列的声音来源。',
    'Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        '它们没有声音，因为为片段选择的声音无法可靠分离 – 可以在编辑器中恢复。',
    'Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        '它们没有声音：此录像中没有单独录制为片段选择的任何声源。',
    'Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        '即时片段没有声音，因为所选声音无法可靠分离 – 可以在编辑器中恢复。',
    'YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand.':
        'YouTube：没有声音的即时片段不会自动上传，只能手动上传。',
    'Als neue Vorlage speichern':
        '保存为新预设',
    'Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.':
        '以输入的名称将所有元素的位置和大小保存为新预设——之后可在上方“预设”中选择。如果名称已存在，Fog Scout 会先询问再替换旧预设。',
    'Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie sind. Ohne diesen Klick ändert sich eine Vorlage nie.':
        '确认后，将当前排列（所有元素的位置和大小）写入所选的自定义预设。仅适用于自定义预设：自带的预设保持不变。不点击这里，预设绝不会改变。',
    'Vorlage speichern':
        '保存预设',
    'Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, geht verloren.':
        '用当前排列覆盖预设“{name}”吗？它原来的内容将丢失。',
    'Überschreiben':
        '覆盖',
    'Layout für {size}, automatisch geladen':
        '{size} 的布局，已自动加载',
    'Vorlage: {name}':
        '预设：{name}',
    'Keine Vorlage angewendet':
        '未应用预设',
    'gespeichert':
        '已保存',
    'geändert, nicht gespeichert':
        '已更改，未保存',
    'geändert':
        '已更改',
    'angewendet':
        '已应用',
    'automatisch angewendet':
        '已自动应用',
    'Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein.':
        '预设绝不会自行改变——只有点击“保存”才会把当前排列写入其中。',
    'Gemerkte Fenstergrössen: {n}':
        '已记住的窗口大小：{n}',
    'Ausrichtung':
        '方向',
    'Quer (nebeneinander)':
        '横向（左右排列）',
    'Hoch (untereinander)':
        '纵向（上下排列）',
    # FSC-0088
    "Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.":
        "这里的游戏画面旁边没有黑边：系统数值在此位置不会显示。请选择“紧贴地图上方”或“自定义位置”。",
    "ohne schwarzen Rand nicht zu sehen – Platz wählen":
        "没有黑边时不显示 – 请选择位置",
    "Leiste (eine Zeile oben)": "横条（顶部一行）",   # FSC-0089
    "Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin.":
        "横条位于顶部中间。“自定义位置”可将其放到别处。",
    "Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.": "未删除任何内容：{file} 已不存在，或现在已是另一个文件。",
    # FSC-0080: the column on the right of the big editor
    "Text & Zoom": "文字和缩放",
    "Mehr": "更多",
    "Namen und anderes im Bild verdecken": "遮住画面中的名字等内容",
    "Text, Pfeile und Formen, dazu die Kamerafahrt": "文字、箭头和形状，以及镜头移动",
    "Tonquellen und Musik": "声音来源和音乐",
    "Alle übrigen Funktionen": "所有其他功能",
    "Tempo und rückwärts": "速度和倒放",
    "Helligkeit und Farbe": "亮度和颜色",
    "Ausschnitt und Blenden": "裁剪和淡入淡出",
    "Mehr Material": "更多素材",
    "Eingaben einblenden": "显示按键操作",
    "Finden": "查找",
    "Marken und Momente": "标记和精彩时刻",
    "KI und Vorlagen": "AI 和模板",
    "Ausgabe": "输出",
    "Short mit Untertiteln": "带字幕的短视频",
    "Format und Qualität": "格式和质量",
    "Einen Clip auf der Zeitleiste anklicken.": "请点击时间轴上的一个片段。",
    "Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben.": "此录像没有记录按键操作。",
    "Diese Regler gelten für das Format „Short / TikTok (9:16)“.": "这些设置用于“短视频 / TikTok（9:16）”格式。",
    "Format „Short / TikTok (9:16)“ einstellen": "设为“短视频 / TikTok（9:16）”",
    "Funktion suchen": "搜索功能",
    "Funktion suchen …": "搜索功能 …",
    "Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F).": "可找到右侧的所有功能，也可用其他说法搜索（Ctrl+F）。",
    "Oben anheften: eigener Knopf unter den vier": "固定到顶部：在四个按钮下方单独显示",
    "Oben nicht mehr anheften": "取消固定",
    "Höchstens zwei – zuerst eine andere Nadel lösen.": "最多两个，请先取消固定另一个。",
    "Marken": "标记",
    "KI": "AI",
    "Short": "短视频",
    "Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück).": "移除此片段的所有框（Ctrl+Z 可恢复）。",
    "Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“.": "格式仍为“短视频 / TikTok（9:16）”，可在“格式和质量”中更改。",
    "Gilt für Clip {n}.": "应用于片段 {n}。",
    "Gilt für den Clip unter dem Abspielkopf.": "应用于播放头所在的片段。",
    "Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.": "向 {ki} 请求的结果：“更多”→“AI 和模板”。",
    "Vorher prüfen lassen: KI und Vorlagen …": "先进行检查：AI 和模板 …",
    "Zensur-Kästen aus der Vorschau übernommen: {n}.": "已从预览带入打码框：{n} 个。",
    "Bild als Foto speichern": "将画面存为照片",
    "Bereich herausgeschnitten.": "已剪掉该区间。",
    "Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben.": "这样就剪掉全部了，至少要保留一段。",
    "Der Bereich ist zu kurz.": "区间太短。",
    "Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür.": "该区间已是这个速度，或者太短无法调整。",
    "Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern.": "标记区间：在时间轴上拖动（不按此按钮时按住 Shift 拖动也可以）。然后可以剪掉它、只保留它或更改它的速度。",
    "Nur das behalten": "只保留这段",
    "Nur der Bereich ist geblieben.": "只保留了该区间。",
    "Rausschneiden": "剪掉",
    "Tempo des Bereichs geändert.": "已更改该区间的速度。",
    "Tempo ändern": "更改速度",
    "Untertitel darin, die mit weg sind: {n}.": "其中一并删除的字幕：{n}。",
    "gekürzt, wird darum genau geschnitten: Speichern dauert länger": "已裁短，因此会精确剪切：保存需要更长时间",
    "Über die Zeitleiste ziehen, um einen Bereich zu markieren.": "在时间轴上拖动以标记区间。",
    "Bereich|Zeitleiste": "区间",
    "Nur hier zensieren": "仅在此处打码",
    "Neuen Kasten aufziehen oder „Namen“: Er gilt nur von {a} bis {b} im Clip.": "拖出一个新框或使用“名字”：它只在片段的 {a} 到 {b} 有效。",
    "Zensiert nur von {a} bis {b} im Clip.": "仅在片段的 {a} 到 {b} 打码。",
    "{n} Kästen, einer je Stelle – einzeln verschieben.": "共 {n} 个框，每处一个，请逐个移动。",
    "Dieser Kasten ist schon da und gilt überall.": "这个框已存在，并且全程有效。",
    "Hier einfügen": "在此处插入",
    "Zensurkasten": "打码框",
    "1 Bild zurück": "后退 1 帧",
    "1 Bild vor": "前进 1 帧",
    "Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt.":
        "将左侧媒体库中的录像拖到时间轴上，即可追加到末尾。",
    "Montage": "拼接",
    "Weitere Aufnahmen (Montage)": "更多录像（拼接）",
    "Zeichen auf der Zeitleiste": "时间轴上的符号",
    "Zeichen auf der Zeitleiste erklären, ein/aus.": "时间轴符号说明，开/关。",
    "{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.": "找到 {n} 处文字，可在“打码”中采用或放弃。",
    # FSC-0096
    'Kontakt':
        '联系方式',
    'Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.':
        '问题、错误和建议：在 Discord 上联系 {name}，或在 GitHub 上反馈。',
    'Namen kopieren':
        '复制名称',
    'Discord-Profil öffnen':
        '打开 Discord 个人资料',
    'Fehler melden':
        '报告错误',
    'Idee oder Feedback':
        '建议或反馈',
    'Feedback auf GitHub':
        '在 GitHub 上反馈',
    'Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto.':
        '在浏览器中打开一个表单。需要 GitHub 账号。',
    'Kopiert: {name}':
        '已复制：{name}',
    'Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.':
        '复制 Discord 名称。在 Discord 的“添加好友”中粘贴。',
    'Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.':
        '在浏览器中打开 Discord 个人资料。需要先在那里登录 Discord。',
    'Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus „Diagnose kopieren“ (Seite Log) hilft beim Suchen.':
        '在浏览器中打开 GitHub 上的错误报告表单。Fog Scout 本身不会发送任何内容。“复制诊断信息”（日志页面）的文本有助于查找原因。',
    'Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.':
        '在浏览器中打开 GitHub 上的建议和反馈表单。Fog Scout 本身不会发送任何内容。',
    'Diese Aufnahme hat keinen Ton.':
        '此录像没有声音。',
    'Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil.':
        '为此需在 OBS 中：设置 → 输出 → 输出模式“高级” → “录像”选项卡 → 勾选音轨 1 到 5。程序会在 DBD 启动时检查这一点，并在“录像”页面中报告；它不会更改 OBS 配置文件中的任何内容。',
    'Aufnehmen mit:':
        '录制方式：',
    'Fog Scout (ohne OBS)':
        'Fog Scout（无需 OBS）',
    'neu':
        '新',
    'Fog Scout nimmt selbst auf':
        'Fog Scout 自行录制',
    'Verstanden, einschalten':
        '明白，开启',
    'Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest.':
        '录制的内容是 Dead by Daylight 的窗口，以及电脑播放的所有声音，包括音乐。之后在“声音”下开启“DBD”，就只录制游戏的声音。',
    'Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch einverstanden sind, sonst kann es strafbar sein.':
        '人声：只要你不开启，Discord 应用就不会被录入。如果它在录制过程中才启动，可能会短暂听到某人的声音。浏览器中的 Discord、TeamSpeak 等始终会被录入。只有在通话中的所有人都同意时才录制，否则可能构成犯罪。',
    'Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht.':
        '画面：请将 DBD 设为“窗口化全屏”。真正的全屏模式下无法录制。',
    'Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. Es löscht das selbst wieder.':
        '为了 F8 和预录，Fog Scout 会在 DBD 运行期间持续写入录像文件夹，暂时最多约 3.3 GB，之后会自行删除。',
    'Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt.':
        '视频保留在你的文件夹中。只有当你使用 YouTube 时才会上传。',
    'Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.':
        '你之前为片段只选择了游戏声音，这里对应“声音”下的“DBD”。如需电脑声音，请在“片段”下勾选。',
    'Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Discord 应用的声音，位于单独的音轨。通话中的所有人都必须同意录制。',
    "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "你的麦克风，位于单独的音轨。通话中的所有人都必须同意录制。",
    "Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. Der PC-Ton kommt von allen Ausgabegeräten.":
        "关闭立即生效，开启从下一次录制起生效。电脑声音取自所有输出设备。",
    'Nur das DBD-Fenster, ohne Overlay.':
        '仅 DBD 窗口，不含覆盖层。',
    'Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen Programmen sein.':
        '即时片段中以及上传对局时的电脑声音。其中也可能包含音乐和其他程序中的人声。',
    'Sekunden vor der Runde mitspeichern':
        '同时保存对局前的几秒',
    'Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\nNur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.':
        'Fog Scout 自行录制 DBD 窗口，并随每一局开始和停止，无需 OBS。\n仅 OBS 支持：切换场景、视频中的覆盖层、设置画质、其他单个程序的声音来源以及一同启动 OBS。',
    'Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.':
        '仅录制 DBD 窗口。DBD 必须设为“窗口化全屏”。',
    'Während einer Aufnahme lässt sich das nicht umstellen.':
        '录制期间无法更改。',
    'Gilt ab der nächsten Aufnahme.':
        '从下一次录制起生效。',
    'Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es dafür nicht.':
        'Fog Scout 在加载画面或地图横幅出现时开始录制，并在检测到对局结束时停止，无需 OBS。',
    'Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.':
        '即使录制在地图横幅出现时才开始，对局的开头也会被录入。为此，Fog Scout 会在 DBD 运行期间持续写入录像文件夹，并自行删除不需要的部分。',
    'Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme verschoben und gelöscht.':
        '每次录像时：对局中按住的按键会保存到录像旁边的一个小文件中，片段编辑器会将其显示为一条轨道，并可将卡片烧录到视频中。该文件会随录像一起移动和删除。',
    'Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.':
        '如果 DBD 在小窗口中运行（画面小于 1920×1080 或比 16:9 更窄），程序不在游戏中显示任何内容，与总开关效果相同。地图识别、统计和录像继续进行。窗口再次变大时，悬浮窗会自动恢复。如果 DBD 占满整个屏幕，悬浮窗会保留。',
    'Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das Programm den Ordner trotzdem.':
        '存放对局录像的文件夹，例如在外部驱动器上。记住的是驱动器而不是其盘符：如果驱动器换了盘符，程序仍能找到该文件夹。',
    'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.':
        '地图横幅在出生几秒后才出现。勾选此框后，大厅之后的加载界面一出现就开始录制，不含大厅，包含出生画面。之后由横幅为录像命名。如果加载后 3 分钟内没有横幅，录制结束并命名为“未知地图”。如果加载后返回大厅，录像命名为“对局未开始”。',
    'Fog Scout zeigt nur, welche dieser Tasten gerade gedrückt sind: W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad (Knöpfe, Trigger, Sticks). Gelesen wird nur während einer Runde und nur, solange DBD das aktive Fenster ist – Tippen in anderen Programmen sieht Fog Scout nie. Nichts davon wird geloggt oder gesendet, und nichts geht an das Spiel; mit „Eingaben mit der Aufnahme speichern“ liegen die Tasten einer Runde als Datei neben ihrer Aufnahme (für den Clip-Editor). Eine offizielle Freigabe von Behaviour gibt es für solche Anzeigen nicht; sie geben keinen Spielvorteil.':
        'Fog Scout 只显示以下按键中当前按住了哪些：W、A、S、D、Q、E、R、Space、Shift、Ctrl、鼠标按键和手柄（按键、扳机、摇杆）。只在对局中且 DBD 为活动窗口时读取，Fog Scout 绝不会看到你在其他程序中的输入。这些内容不会写入日志或发送出去，也不会传给游戏；开启“随录像保存输入”后，一局的按键会作为文件保存在其录像旁边（供片段编辑器使用）。Behaviour 并未正式批准此类显示；它们在游戏中不提供任何优势。',
    'Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.':
        '除了可听到的声音，录像和即时片段还把每个声源（包括未选的）各存为单独的音轨。开启：最多上传一条音轨。片段使用播放时听到的声音（如果你关闭了所有声源，则没有声音），对局使用为即时片段勾选的声源混音。因此如果你为此选择了 Discord 和麦克风，它们就会包含在内。如果无法确定哪个声源在哪条音轨上（例如 1.61 之前版本的对局和片段，或刚在 OBS 中更改声音之后），则不会上传，Fog Scout 会说明。Fog Scout 以录制时报告的音轨为准，不检查声音本身。你的文件保持不变，为此制作的副本在上传后删除。关闭：文件连同所有音轨一起上传。',
    'Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und räumt alte Aufnahmen nach Grösse auf.':
        '无论是否使用 OBS，Fog Scout 会录制每一局，按地图和杀手命名文件，用 F8 设置标记，并按大小清理旧录像。',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        '你的录像中也可能听到其他人的声音 – 来自 Discord、麦克风或电脑声音。请事先告诉他们，并且只在通话中所有人都同意时录制；在许多地方这是必须的。即时片段（F8）和上传到 YouTube 也是如此。',
    'Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        '再次去除 Discord：它位于单独的音轨。请在片段编辑器中关闭它 并重新保存 – 新文件就不含 Discord。录像和即时片段本身仍保留声音。哪些声音上传到 YouTube，可在 设置 → 连接 → YouTube 中设定。',
    'Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.':
        '电脑声音和背景中可能包含音乐和其他程序中的人声。音乐的权利可能属于他人。',
    'Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '即时片段中你的麦克风声音。通话中的所有人都必须同意录制。',
    'F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8 会将最后几秒以 MP4 保存到“Clips”文件夹，画面不重新编码，几秒即可完成。音轨 1 是下方选择的混音（任何播放器都能播放），其后是所选的各个声源，供片段编辑器使用。为此，Fog Scout 会在 DBD 运行期间持续写入录像文件夹，并自行删除不需要的部分。F8 仍会在对局录像中设置标记。',
    'PC-Ton':
        '电脑声音',
    'Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        '电脑播放的其他所有声音，单独一条音轨，不含 DBD 和 Discord 应用。也包括音乐、浏览器和其他语音程序。',
    'Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen.':
        '录像中缺少背景声音：Windows 没有提供，或者同时打开了两个 Discord 程序。',
    'Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf.':
        '录像中缺少 DBD 的声音：Windows 没有提供。Fog Scout 不会录制其他声音来代替。',
    'Nur der Ton von Dead by Daylight.':
        '只有 Dead by Daylight 的声音。',
    'Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“.':
        '只有 Dead by Daylight 的声音，不含音乐、浏览器和其他程序。会取代“电脑声音”。',
    'Nur der Ton von DBD':
        '只录 DBD 的声音',
    'Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus.':
        '这样 Windows 只录制 Dead by Daylight 的声音，不含音乐、浏览器和其他程序，“电脑声音”会随之关闭。',
    'Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert.':
        '为此，Fog Scout 会把 DBD 窗口对应的进程编号告诉 Windows。它只用于声音，只在录制或保留最后几秒时使用，不会保存到任何地方。游戏不会被打开、读取或更改。',
    'Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt.':
        'Dead by Daylight 的开发商既没有检查过，也没有明确允许这种做法。',
    'Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.':
        '当前正在录制：从现在起，这段录像里将没有游戏声音。最好在本局结束后再切换。',
    'Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        '电脑播放的所有声音，不含 Discord 应用。也包括音乐、浏览器和其他语音程序。',
    'Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton.':
        'Discord 语音聊天。关闭 = 片段中没有 Discord 声音。',
    'Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.':
        '你的麦克风。关闭 = 片段中没有麦克风的声音。',
    'Still in dieser Aufnahme: {names}.':
        '此录像中无声：{names}。',
    'Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.':
        '此处不清楚各音轨的内容。听到的是第一条音轨。',
    'keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln, zum Beispiel weil sie den PC-Ton statt „DBD“ hat. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        '此录像中没有单独录制任何所选声源，例如因为它包含的是电脑声音而不是“DBD”。取消勾选“仅上传可听到的声音”后，会连同所有音轨一起上传',
    'Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        '即时片段没有声音：此录像中没有单独录制为其选择的任何声源。',
    'Diese Aufnahme lässt sich nicht pausieren.':
        '此录像无法暂停。',
    'mit dieser Aufnahme gibt es keine Sofort-Clips':
        '此录像不支持即时片段',
    'Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.':
        'Discord 在此没有单独的音轨：只能开启或关闭。',
    'Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.':
        '游戏在此没有单独的音轨：游戏开启时，其音量适用于全部声音。',
    'Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.':
        '此处无法播放声音。画面会继续播放，导出不受影响。',
    'Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …':
        '显卡中断了编码，正在用处理器编码 {file}…',
    'Kodiere {file} mit dem Prozessor … {n} %':
        '正在用处理器编码 {file} … {n}%',
    'Export mit der Grafikkarte abgebrochen: {why}':
        '使用显卡的导出已中断：{why}',
    'Der Prozessor hat übernommen.':
        '已改由处理器完成。',
    'Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        '录像是黑屏（连续第 {n} 局）：{file}。请在 DBD 的“图像”设置中选择“窗口化全屏”。',
    'Aufnahme liegt ausserhalb des Aufnahmeordners: {path}':
        '录像位于录像文件夹之外：{path}',
    'Aufnahme nicht möglich':
        '无法录制',
    'Aufnahme nicht möglich: {why}':
        '无法录制：{why}',
    'Das Aufnahme-Laufwerk ist fast voll.':
        '录制磁盘快满了。',
    'Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein.':
        'DBD 窗口宽度超过 4096 像素，显卡无法录制这么宽的画面。请在 DBD 中设置较低的分辨率。',
    'Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei.':
        '录制中没有麦克风声音：Windows 找不到麦克风或不允许使用。',
    'Der Aufnahmeordner ist nicht erreichbar.':
        '无法访问录制文件夹。',
    'Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her.':
        '录制中没有电脑声音：Windows 未提供该声音。',
    'Die Aufnahme hat nicht reagiert.':
        '录制没有响应。',
    'Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.':
        '录制中断了。详情请查看日志。',
    'Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner.':
        '无法将录制合并为一个文件。各部分仍保留在录制文件夹中。',
    'Die letzten Sekunden liessen sich nicht speichern.':
        '无法保存最后几秒。',
    'Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen.':
        '录制中没有 Discord：它没有打开。启动后会立即开始录制它。',
    'Fog Scout versucht es später noch einmal.':
        'Fog Scout 稍后会再试一次。',
    'Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation).':
        'Windows 缺少录制所需的组件（Media Foundation）。',
    'Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon.':
        '打开了两个 Discord 程序。在关闭其中一个之前，录制中没有电脑声音。',
    'Aufnahme sieht beschädigt aus ({why}): {file}':
        '录像似乎已损坏（{why}）：{file}',
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein oder starte DBD neu.':
        '录像只有静止画面（连续第 {n} 局）：{file}。请在 DBD 的“图像”设置中选择“窗口化全屏”，或重启 DBD。',
    'Aufnahmen mit Fog Scout':
        '用 Fog Scout 录像',
    'Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles.':
        '录制已停止 – 本局的剩余部分或全部缺失。',
    'Die Aufnahme war schon zu Ende':
        '录制已经结束',
    'Die Grafikkarte kann dieses Bild nicht aufnehmen.':
        '显卡无法录制此画面。',
    'Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.':
        '最后几秒没有被保留：在下次启动 DBD 之前没有即时片段（F8）和预录。',
    'Die letzten {n} s':
        '最后 {n} 秒',
    'Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten.':
        'Fog Scout 以管理员身份运行，这样不会录制。请正常启动。',
    'Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'Fog Scout 录制每一局：在地图横幅时开始，对局结束时停止。关闭：不开始新录像，也没有 F8 片段；正在进行的录像照常随对局结束。其他所有设置在“设置 → 录像”中。',
    'Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'Fog Scout 会自动录制每个对局，并按地图和角色命名。F8 保存片段，编辑器负责剪辑。',
    'Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        '没有 DBD 的画面。请在 DBD 的“图像”设置中选择“窗口化全屏”。',
    'Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        '现在无法重启：正在进行对局或录制，或正在保存剪辑。请稍后再试。',
    'Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        '还没有录像，从下一个地图横幅起开始录制。对局显示在这里，片段（F8 或来自编辑器的）显示在“片段”选项卡中。',
    'Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '更新已锁定：正在录制——重启会结束录制。请先停止录制，然后再次点击“更新并重启”。',
    'Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner geschrieben.':
        '录制进行中，不会补录任何内容，录像正在写入录像文件夹。',
    'die Aufnahme endete vor dem Rundenende':
        '录制在对局结束前就停止了',
    'die Aufnahme ist nicht angelaufen':
        '录制没有开始',
    'die Aufnahme liess sich nicht vorbereiten':
        '无法准备录制',
    'die letzten Sekunden laufen gerade nicht mit':
        '目前没有保留最后几秒',
    'die letzten Sekunden liessen sich nicht speichern':
        '无法保存最后几秒',
    'die letzten {n} s für F8 laufen mit':
        '为 F8 保留最后 {n} 秒',
    'nicht benutzt':
        '未使用',
    'nicht bereit':
        '未就绪',
    'Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        '没有录像：对局录像和片段会显示在这里，“导入”可导入其他视频文件。',
    # ---- FSC-0112: the picture source in OBS
    'Bildquelle neu eingepasst: {name} ({old} → {new})': '已重新适配画面来源：{name}（{old} → {new}）',
    'Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → Transformieren → An Bildschirm anpassen“ (Strg+F).':
        '画面没有填满录像。在 OBS 中点击来源“{name}”，然后选择“编辑 → 变换 → 比例适配屏幕”（Ctrl+F）。',
    # ---- FSC-0110: the pages of the big editor
    'Ab hier':
        '从这里起',
    'Bis hier':
        '到这里止',
    'Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie.':
        '以数字表示的颜色，例如 #ff8800，按回车键应用。',
    'Diesen Kasten entfernen (Strg+Z holt ihn zurück).':
        '移除此框（Ctrl+Z 可恢复）。',
    'Dieser Ton-Clip':
        '此音频片段',
    'Eigene Musik (Spur A2)':
        '自己的音乐（音轨 A2）',
    'Farbton':
        '色相',
    'Freie Farbe':
        '自选颜色',
    'Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt.':
        '自选颜色：单击可在下方打开选择，最后一次的颜色会被记住。',
    'Ganze Aufnahme':
        '整个录像',
    'Gefundener Text':
        '找到的文字',
    'Gespeichert':
        '已保存',
    'Hinzufügen':
        '添加',
    'Kasten {n}':
        '框 {n}',
    'Kästen in diesem Clip':
        '此片段中的框',
    'OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'OBS 在那里没有录到任何内容。请在 OBS 中检查：来源位于录制场景中、未静音、已勾选音轨。',
    'Retusche':
        '修补',
    'Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur und Export-Einstellungen dieser Aufnahme.':
        '保存 = 供继续编辑的项目（Ctrl+S）：此录像的剪辑、裁剪、绘图、打码和导出设置。',
    'Exportieren = das fertige Video.':
        '导出 = 完成的视频。',
    'Sättigung und Helligkeit':
        '饱和度和亮度',
    'Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin.':
        '打码已关闭：完成的片段中不会有这些框。',
    'Zuschauen':
        '观战',
    'in OBS aus':
        'OBS 中已关闭',
    'keine Quelle':
        '没有来源',
    'nichts aufgenommen':
        '未录到内容',
    "Noch nichts geändert – das Projekt entsteht mit der ersten Änderung.":
        "还没有任何更改，第一次更改后会创建项目。",
    "Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.": "上传到 YouTube：请先在设置的“连接”中连接 YouTube。",
    "Clip teilen": "分享片段",
    "Das Video ist auf YouTube, sein Link kommt gleich.": "视频已在 YouTube 上，链接马上就到。",
    "Editor": "编辑器",
    "Lautstärke: {n} %": "音量：{n} %",
    "Mehr: Aufnahmen nachtragen …": "更多：补录遗漏的录像 …",
    "Nur Spielbild": "仅游戏画面",
    "Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige.": "仅游戏画面：不显示录像的黑边。只影响显示。",
    "Qualität und OBS-Werte": "画质与 OBS 数值",
    "Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.": "已在 YouTube 上。链接和重新上传在“…”中。",
    "Ton aus / an": "声音关 / 开",
    "Wartet schon auf das Hochladen zu YouTube.": "已在等待上传到 YouTube。",
    "{n} Aufnahmen markiert": "已标记 {n} 个录像",
    "{n} Clips markiert": "已标记 {n} 个片段",
    "Alle zurücksetzen": "全部重置",
    "Anzeige im Spiel": "游戏内显示",
    "Automatik und Farben": "自动与颜色",
    "Bei einem Down stoppen": "有人倒地时停止",
    "Chase starten": "开始追逐",
    "Chase stoppen": "停止追逐",
    "Die längere Chase bekommt den Punkt.": "追逐时间更长的一方得分。",
    "Dort lässt es sich auch mit der Maus verschieben.": "在那里也可以用鼠标移动。",
    "Dunkle Fläche": "深色背景",
    "Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki.": "再按一次会重新开始。时间为最高等级，来自 Dead by Daylight Wiki。",
    "Hook-Stufen zeigen": "显示挂钩阶段",
    "Im Overlay …": "在叠加层中 …",
    "Im Spiel": "游戏中",
    "Noch keine Runde – sie steht hier, sobald beide Seiten dran waren.": "还没有对局——双方都轮过后会显示在这里。",
    "Punkt geholt": "得分",
    "Punkt: {name}": "得分：{name}",
    "Runde {n}": "第 {n} 局",
    "Seite wechseln": "换另一方",
    "Taste für „{action}“": "“{action}”的按键",
    "Ton am Ende": "结束时提示音",
    "Unentschieden": "平局",
    "Unhook automatisch starten": "自动开始救人计时",
    "höchstens 10 s darunter": "最多少 10 秒",
    "ist als Nächstes dran": "下一个",
    "länger als der Gegner": "比对手更长",
    "s": "秒",
    "weiter darunter": "少得更多",
    # FSC-0095: the guide for the match data
    "Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog Scout das übernehmen.":
        "以后只需在玩完后打开统计页面。也可以在“设置 → 比赛数据”中让 Fog Scout 代劳。",
    "Adresse kopieren":
        "复制地址",
    "Adresse kopiert.":
        "地址已复制。",
    "Anderer":
        "其他",
    "Anleitung öffnen":
        "打开指南",
    "Auf Tampermonkey klicken und „Berechtigungen“ öffnen.":
        "点击 Tampermonkey，打开“权限”。",
    "Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.":
        "在页面上选择你的浏览器并添加扩展。",
    "Auf der Stats-Seite anmelden":
        "登录统计页面",
    "Bei Tampermonkey auf „Details“ klicken.":
        "在 Tampermonkey 处点击“详情”。",
    "Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?":
        "你是否已登录统计页面，页面上是否显示比赛？",
    "Das Einrichten dauert ein paar Minuten und ist nur einmal nötig.":
        "设置需要几分钟，只需做一次。",
    "Das Skript liess sich nicht kopieren. Mehr dazu steht im Log.":
        "无法复制脚本。详情见日志。",
    "Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert keine Namen anderer Spieler.":
        "脚本只读取统计页面自己加载的内容，不会额外请求任何数据，也不保存其他玩家的名字。",
    "Dein Login bleibt im Browser, Fog Scout sieht ihn nie.":
        "你的登录信息留在浏览器中，Fog Scout 永远看不到。",
    "Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.":
        "你的脚本已过时。请点击“安装脚本”，并在 Tampermonkey 中确认。",
    "Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus („Developer mode“).":
        "开启用户脚本开关（“Allow User Scripts”）或开发者模式（“Developer mode”）。",
    "Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen Match-Dateien und löscht sie danach.":
        "浏览器保存下载内容的文件夹。Fog Scout 只读取其中自己的比赛文件，读取后将其删除。",
    "Die Adresse kopieren und oben im Browser einfügen: {address}":
        "复制地址并粘贴到浏览器顶部的地址栏：{address}",
    "Die Anleitung zeigt die Schritte für diesen Browser.":
        "指南会显示适用于此浏览器的步骤。",
    "Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.":
        "无法删除该文件。你可以自行删除。",
    "Die Seite der Erweiterungen öffnen und Tampermonkey suchen.":
        "打开扩展页面，找到 Tampermonkey。",
    "Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.":
        "无法打开页面。请将地址复制到浏览器中。",
    "Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.":
        "连接正常，但统计页面上还没有比赛。",
    "Diesen Ordner gibt es gerade nicht: {folder}":
        "此文件夹当前不存在：{folder}",
    "Dieser Ordner lässt sich nicht lesen: {folder}":
        "无法读取此文件夹：{folder}",
    "Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt weiter.":
        "让 Fog Scout 一直开在浏览器旁边。关闭指南后，下次会从同一步继续。",
    "Schliesst die Anleitung. Sie merkt sich, wo du bist.":
        "关闭指南。它会记住你进行到哪一步。",
    "Ereignisse":
        "事件",
    "Notiz":
        "备注",
    "Datum":
        "日期",
    "Punkte":
        "分数",
    "Angaben zur Runde":
        "对局信息",
    "Ein Klick springt kurz davor ins Video.":
        "点击即可跳到视频中该事件稍前的位置。",
    "Einen Schritt zurück.":
        "返回上一步。",
    "Es kommt nichts an?":
        "什么都没收到？",
    "Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.":
        "已保存 {n} 场比赛。你仍可以按步骤操作。",
    "Genaue Kills, Escapes und Bloodpoints":
        "准确的击杀、逃脱和血点",
    "Geschafft":
        "完成",
    "Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf Englisch „Developer mode“.":
        "如果没有这个开关：在扩展页面开启开发者模式，英文为“Developer mode”。",
    "Hilfe von Tampermonkey":
        "Tampermonkey 帮助",
    "In welchen Ordner speichert dein Browser?":
        "你的浏览器保存到哪个文件夹？",
    "Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?":
        "脚本是否已在 Tampermonkey 中、已启用并完整粘贴？",
    "Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden.":
        "第 3 步的开关是否已开启？然后重新加载统计页面。",
    "Je nach Version des Browsers heissen die Schalter etwas anders.":
        "不同版本的浏览器中，开关名称可能略有不同。",
    "Kopiert das Skript in die Zwischenablage.":
        "将脚本复制到剪贴板。",
    "Kopiert die Adresse in die Zwischenablage.":
        "将地址复制到剪贴板。",
    "Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.":
        "已复制。在 Tampermonkey 中选择“添加新脚本”，全部替换（Ctrl+A、Ctrl+V），再按 Ctrl+S 保存。",
    "Match-Daten einrichten":
        "设置比赛数据",
    "Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg.":
        "都找不到？Tampermonkey 的帮助会告诉你怎么做。",
    "Nimm das Konto, mit dem du spielst.":
        "请使用你玩游戏的账号。",
    "Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu.":
        "请选择你用来登录统计页面的浏览器，后续步骤会与之对应。",
    "Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen.":
        "允许用户脚本。如果 Firefox 在添加时就询问：请同意。",
    "Ohne diesen Schalter passiert nichts.":
        "不开启这个开关，什么都不会发生。",
    "Ordner wählen …":
        "选择文件夹 …",
    "Schalter im Browser umlegen":
        "打开浏览器中的开关",
    "Schalter zeigen":
        "显示开关",
    "Schaut wieder in den Download-Ordner von Windows.":
        "重新查看 Windows 的下载文件夹。",
    "Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt alle noch einmal.":
        "以前设置过？那么脚本只保存新的比赛。“重新保存所有比赛”会再次获取全部。",
    "Seite konnte nicht geöffnet werden: {error}":
        "无法打开页面：{error}",
    "Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie.":
        "没有这些数据，Fog Scout 也能统计连胜。准确的数字在 Dead by Daylight 的统计页面上。浏览器会把它们保存到文件，由 Fog Scout 读取。",
    "Skript installieren":
        "安装脚本",
    "Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.":
        "文件一到，这里就会自动继续。Fog Scout 每隔几秒查看一次。",
    "Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}":
        "浏览器保存到了别处？Fog Scout 查看的是这个文件夹：{folder}",
    "Tampermonkey hinzufügen":
        "添加 Tampermonkey",
    "Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine Matches speichert.":
        "Tampermonkey 是一个浏览器扩展。它运行保存比赛的小脚本。",
    "Tampermonkey öffnen":
        "打开 Tampermonkey",
    "Warten auf deine Matches":
        "正在等待你的比赛",
    "Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.":
        "等待页面显示你的比赛，脚本随后会自动保存。",
    "Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.":
        "请在游戏结束后继续：Dead by Daylight 运行期间，Fog Scout 不会打开任何页面。",
    "Welchen Browser benutzt du?":
        "你用哪个浏览器？",
    "Wieder der Download-Ordner":
        "改回下载文件夹",
    "Zum nächsten Schritt.":
        "前往下一步。",
    "Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.":
        "请先选择浏览器，然后这里会显示下一步操作。",
    "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.":
        "打开指南：一步一步让击杀、逃脱和血点计入统计。",
    "Zurück zu Schritt 3.":
        "返回第 3 步。",
    "{name} ist da, lässt sich aber noch nicht lesen.":
        "{name} 已到达，但暂时无法读取。",
    "{n} Matches gelesen, davon {new} neu.":
        "已读取 {n} 场比赛，其中 {new} 场为新比赛。",
    "{n} Matches gelesen. Alle waren schon bekannt.":
        "已读取 {n} 场比赛，全部为已有比赛。",
    "Öffnet die Hilfe auf tampermonkey.net in deinem Browser.":
        "在浏览器中打开 tampermonkey.net 上的帮助。",
    "Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.":
        "打开统计页面。脚本会再次保存最近 30 场比赛。",
    "Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.":
        "如果打开的不是你用的浏览器，请把地址复制过去。",
    "Öffnet stats.deadbydaylight.com in deinem Browser.":
        "在浏览器中打开 stats.deadbydaylight.com。",
    "Öffnet tampermonkey.net in deinem Browser.":
        "在浏览器中打开 tampermonkey.net。",
    "„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“.":
        "开启允许用户脚本的开关，英文为“Allow User Scripts”。",
    "„Stats-Seite öffnen“ klicken und dich dort anmelden.":
        "点击“打开统计页面”并在那里登录。",
    "„Tampermonkey öffnen“ klicken.":
        "点击“打开 Tampermonkey”。",
    "„Skript installieren“ klicken.":
        "点击“安装脚本”。",
    "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.":
        "一步一步引导你设置比赛数据，并记住你进行到哪一步。",
    'Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.':
        '附加品：所选杀手的全部附加品。计算其中带有 Haste、Hindered、Mangled 或动作速度效果的；能力本身只在所选附加品强化它时才计入。',
    # FSC-0115: the calculator's page
    "Reparieren":
        "修理",
    "Heilen":
        "治疗",
    "Bewegung":
        "移动",
    "Vaults":
        "翻越",
    "Totems, Tore":
        "图腾、大门",
    "Am Haken":
        "挂钩",
    "Angriffe":
        "攻击",
    "Ein Generator, alle zusammen":
        "一台发电机，全员一起",
    "wirkt hier nicht":
        "此处无效",
    "nicht berechnet":
        "未计算",
    "kein Einfluss":
        "无影响",
    "Keine Perks":
        "无技能",
    "Items und Add-ons":
        "道具和附加品",
    "Kicks des Killers":
        "杀手的踢击",
    "Add-ons des Killers":
        "杀手的附加品",
    "Dein Ergebnis":
        "你的结果",
    "Was die grosse Zahl zeigt":
        "大号数字的含义",
    "Gespeicherter Build":
        "已保存的配装",
    "Name des Builds":
        "配装名称",
    "Gespeichert: {name}":
        "已保存：{name}",
    "Build löschen":
        "删除配装",
    "„{name}“ aus den gespeicherten Builds löschen?":
        "要从已保存的配装中删除“{name}”吗？",
    "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – darum können sich die Zahlen unterscheiden.":
        "条形按顺序逐项累加。“哪个影响最大？”则显示只去掉这一项时会有什么变化，因此数字可能不同。",
    "Was bringt am meisten?":
        "哪个影响最大？",
    "Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.":
        "尚未选择任何内容。配装中的内容会按效果大小显示在这里。",
    "Meine Builds":
        "我的配装",
    "Letztes Loadout übernehmen":
        "使用上次配装",
    "So kommt die Zeit zustande":
        "时间的构成",
    "So kommt das Tempo zustande":
        "速度的构成",
    "Für alle":
        "全部放入",
    "Great Checks":
        "完美检定",
    "Verfehlt":
        "失败",
    "Kicks je Generator":
        "每台发电机踢击",
    "Weg nach Kick":
        "踢后离开",
    "Laufweg":
        "路程",
    "Alle Ergebnisse":
        "全部结果",
    "In die gewählte Karte laden":
        "载入所选卡片",
    "In dieser Karte ist noch nichts gewählt.":
        "此卡片中尚未选择任何内容。",
    "Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.":
        "最多只能保存 {n} 个配装，请先删除一个。",
    "Geladen: {name}":
        "已载入：{name}",
    "Gelöscht: {name}":
        "已删除：{name}",
    "fünf, alle zusammen":
        "五台，全员一起",
    "ein Generator, alle":
        "一台，全员",
    "fünf, jeder allein":
        "五台，各自单独",
    "Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.":
        "没有基础值，此处无可分解的内容。",
    "Perk für {who}, Platz {n}":
        "{who}的技能，第 {n} 格",
    "Add-on für {who}, Platz {n}":
        "{who}的附加品，第 {n} 格",
    "Item für {who}":
        "{who}的道具",
    "Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.":
        "请先在上方选择杀手，其附加品会显示在这里。",
    "Zuerst ein Item wählen – seine Add-ons stehen dann hier.":
        "请先选择道具，其附加品会显示在这里。",
    "Für dieses Item gibt es keine Add-ons.":
        "此道具没有附加品。",
    "Rechnet mit {n} % Great Skill Checks.":
        "按 {n} % 完美技能检定计算。",
    "der Killer kostet":
        "杀手耗时",
    "Killer wählen":
        "选择杀手",
    "Spart {t} bei „{what}“.":
        "“{what}”节省 {t}。",
    "Kostet {t} bei „{what}“.":
        "“{what}”增加 {t}。",
    "Ändert „{what}“ um {t}.":
        "“{what}”变化 {t}。",
    "Zählt hier mit, ändert mit diesen Builds aber nichts.":
        "在此计入，但在当前配装下没有变化。",
    "Tokens: {names}":
        "标记：{names}",
    "Build speichern":
        "保存配装",
    "Vergleich merken":
        "留作比较",
    "Perks":
        "技能",
    "Items":
        "道具",
    "Auf ein Feld klicken: hier steht, was es bringt.":
        "点击一个方块，这里会显示它的效果。",
    "Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich.":
        "不影响此结果，而是影响其他方面。",
    "Ohne berechenbare Wirkung.":
        "没有可计算的效果。",
    "sortiert nach Wirkung auf dein Ergebnis":
        "按对结果的影响排序",
    "An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird.":
        "开：仅显示会改变结果的内容。关：显示全部，包括此处无效或未计算的内容。",
    "Auswahl":
        "选择",
    "leer":
        "空",
    "Nichts gefunden.":
        "未找到任何内容。",
    "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen nur auf diesem PC.":
        "显示或隐藏已保存的配装：载入、删除，并为下一个命名。它们只保存在这台电脑上。",
    "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten Match-Daten in den Rechner.":
        "将已导入比赛数据中最新一局的技能、道具或杀手及附加品带入计算器。",
    "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem Inhalt. Derselbe Name ersetzt den alten Stand.":
        "以“我的配装”中输入的名称保存所选卡片的配装；未命名时按其内容命名。同名会替换旧的。",
    "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte des Killers.":
        "将已保存的配装放入所选卡片。杀手配装始终放入杀手的卡片。",
    "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.":
        "从列表中删除已保存的配装。卡片中的内容保持不变。",
    "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.":
        "将当前选择（配装和假设）记为配装 A。之后它会在顶部和表格中与你的更改并列显示，便于比较两套配装。",
    "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu bleibt gemerkt.":
        "逐步显示配装和杀手如何改变结果。展开或收起状态会被记住。",
    "Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf das Feld.":
        "将所示内容放入所选格子。双击方块也可以。",
    "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. Ein Item ersetzt das bisherige.":
        "将所示内容放入队伍中每位尚未拥有且有空格的逃生者。道具会替换现有道具。",
    "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.":
        "清空所选格子。右键点击格子或按 Del 也可以。",
    "Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.":
        "将所选卡片的配装（技能、道具、附加品）应用到队伍中的所有逃生者。",
    # FSC-0100: OBS einrichten
    "Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und Passwort hier eintragen.":
        "手动设置：在 OBS 中打开 工具 → WebSocket 服务器设置，启用服务器，然后在这里填写端口和密码。",
    "Bitte OBS schliessen. Danach geht es von selbst weiter.":
        "请关闭 OBS，之后会自动继续。",
    "Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst.":
        "现在请打开 OBS，Fog Scout 会自动连接。",
    "OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen.":
        "OBS 没有响应。请关闭 OBS 后重新打开。",
    "OBS ist verbunden. Port und Passwort sind übernommen.":
        "OBS 已连接，端口和密码已自动填入。",
    "Fog Scout läuft als Administrator und ändert dann nichts an OBS.":
        "Fog Scout 正以管理员身份运行，此时不会更改 OBS 的任何设置。",
    "OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com.":
        "未找到 OBS。可在 obsproject.com 免费下载。",
    "Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann.":
        "你的 OBS 是便携版，Fog Scout 无法为它设置。",
    "Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit steuern, darum schaltet Fog Scout ihn nicht ein.":
        "OBS 的 WebSocket 服务器设置为无密码。你网络中的其他设备可能借此控制 OBS，因此 Fog Scout 不会启用它。",
    "Fog Scout kann die Einstellungen von OBS nicht sicher ändern.":
        "Fog Scout 无法安全地更改 OBS 的设置。",
    "Zu lange auf OBS gewartet. Versuche es noch einmal.":
        "等待 OBS 的时间过长，请再试一次。",
    "Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen.":
        "端口或密码在此期间已被手动更改，因此没有自动填入。",
    "Der WebSocket-Server in OBS ist schon eingeschaltet.":
        "OBS 中的 WebSocket 服务器已启用。",
    # the page "Einstellungen" (FSC-0118)
    "Zeigt oder verbirgt die Karte.": "显示或隐藏地图。",
    "Nächste Fassung derselben Map.": "同一地图的下一个版本。",
    "Karte im Spiel mit der Maus ziehen.": "在游戏中用鼠标拖动地图。",
    "Dreht um 90 Grad.": "旋转 90 度。",
    "Bei Maps mit mehreren Etagen.": "适用于多层地图。",
    "Sucht den Map-Namen sofort.": "立即查找地图名称。",
    "Nimmt die Karte weg und sucht neu.": "移除地图并重新查找。",
    "Zählt für deine Serie.": "计入你的连胜。",
    "Beendet deine Serie.": "结束你的连胜。",
    "Speichert zugleich den Sofort-Clip.": "同时保存即时片段。",
    "Auch ausserhalb einer Runde.": "对局之外也可用。",
    "Stoppt alle vier.": "停止全部四个。",
    "Du wechselst zwischen Killer und Survivor.": "在杀手和幸存者之间切换。",
    "So sieht Fog Scout aus.": "Fog Scout 的外观。",
    "Was beim Anmelden und Minimieren geschieht.": "登录和最小化时的行为。",
    "Sicherung": "备份",
    "Damit nichts verloren geht.": "确保不会丢失任何内容。",
    "Fog Scout fragt vorher nach.": "Fog Scout 会先询问。",
    "Im Match": "比赛中",
    "Was Fog Scout vom Bildschirm liest.": "Fog Scout 从屏幕读取的内容。",
    "Sprache im Spiel": "游戏语言",
    "Map-Namen": "地图名称",
    "Selten nötig.": "很少需要。",
    "Nach der Runde": "对局之后",
    "Beginn und Ende": "开始和结束",
    "Bild und Ton": "画面和声音",
    "Was im Video zu sehen und zu hören ist.": "视频中看到和听到的内容。",
    "Mehr mit OBS": "OBS 的更多功能",
    "Von stats.deadbydaylight.com.": "来自 stats.deadbydaylight.com。",
    "Runden, die nicht als normale zählen.": "不算作正常对局的对局。",
    "Dienste": "服务",
    "Jeder ist freiwillig. Fog Scout läuft auch ohne.": "均为可选。没有它们 Fog Scout 也能运行。",
    "Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken.": "在游戏中同样有效。要更改，请点击按键再按下新的按键。",
    "Pop-up": "弹窗",
    "Ganze Platte": "整个磁盘",
    "Sprache / Language": "语言 / Language",
    "Für Fog Scout. Die Sprache im Spiel steht unter Erkennung.": "用于 Fog Scout。游戏语言在“识别”中设置。",
    "Hell, dunkel oder fast schwarz für OLED-Bildschirme.": "浅色、深色，或适合 OLED 屏幕的近黑色。",
    "Für Schalter, Knöpfe und Markierungen.": "用于开关、按钮和高亮。",
    "Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe.": "深绿色背景，纸张般的浅色文字，琥珀色点缀。",
    "Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel.": "用于 Fog Scout 的所有页面，不影响游戏中的叠加层。",
    "Anordnung": "排列",
    "Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge.": "页面、标签和卡片恢复原来的顺序。",
    "Startet nach der Anmeldung und wartet unten rechts bei der Uhr.": "登录后启动，并在右下角时钟旁等待。",
    "Beim Minimieren zur Uhr": "最小化到时钟旁",
    "Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es zurück.": "窗口从任务栏消失。双击图标即可恢复。",
    "Führt noch einmal Schritt für Schritt durch das Wichtigste.": "再次逐步引导你完成最重要的设置。",
    "Version": "版本",
    "Fragt GitHub, nur bei diesem Klick.": "仅在点击时查询 GitHub。",
    "Neue Version": "新版本",
    "Installiert wird nie, solange DBD läuft.": "DBD 运行时绝不安装。",
    "Updates beim Start holen": "启动时获取更新",
    "Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben.": "仅通过快捷方式。你自己的修改永远不会被覆盖。",
    "Tägliche Kopie": "每日副本",
    "Runden und Match-Daten, jeweils die letzten 14 Stände.": "对局和比赛数据，各保留最近 14 份。",
    "Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen.":
        "对局、比赛数据、设置和自定义地图合为一个文件。不含录像。",
    "In eine Datei speichern oder aus einer Datei laden.": "保存到文件或从文件加载。",
    "Ordner": "文件夹",
    "Deine Daten und die mitgelieferten Karten im Explorer.": "在资源管理器中打开你的数据和自带地图。",
    "Fragt vorher nach und legt eine Kopie an.": "会先询问并创建副本。",
    "Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog Scout neu.":
        "对局、比赛数据、自定义图片和笔记会保留。之后 Fog Scout 重新启动。",
    "Map automatisch erkennen": "自动识别地图",
    "Die passende Karte erscheint, sobald der Map-Name im Spiel steht.": "游戏中一出现地图名称，就会显示对应的地图。",
    "Nach der Runde ausblenden": "对局后隐藏",
    "Auch in der Lobby, beim Laden und wenn DBD zu ist.": "在大厅、加载时和 DBD 关闭时也会隐藏。",
    "In Menüs ausblenden": "在菜单中隐藏",
    "Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc.": "游戏中显示鼠标指针时，例如按下 Esc。",
    "Punkte mitzählen": "统计分数",
    "Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde.": "统计右上角的分数，并按类别随对局保存。",
    "Ergebnis mitschreiben": "记录结果",
    "Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind.": "结束时记下谁逃脱了，直到有官方数据。",
    "Sprachen im Spiel": "游戏中的语言",
    "In welchen Sprachen Fog Scout Map-Namen sucht.": "Fog Scout 用哪些语言查找地图名称。",
    "Sprache selbst erkennen": "自动识别语言",
    "Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu.": "如果游戏使用其他语言，会自动添加。",
    "Auch erkennen, wenn etwas über DBD liegt": "DBD 被遮挡时也识别",
    "Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist.": "例如浏览器窗口。仅当 DBD 在后台时。",
    "Wie oft nachsehen": "查看频率",
    "Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung.": "查看越频繁，识别越早，占用也越多。",
    "Verdecktes Fenster, wie oft nachgesehen wird": "窗口被遮挡时的查看频率",
    "Mit Ton, damit du in der Wartezeit etwas anderes tun kannst.": "带提示音，等待时你可以做别的事。",
    "READY nicht vergessen": "别忘了准备",
    "Wenn der Countdown abläuft und du noch nicht bereit bist.": "倒计时即将结束而你还没准备时。",
    "Runde ohne Blutpunkte": "没有血点的对局",
    "Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht.": "对局后数量不变，可能已达上限。",
    "Eine Minute nach Beginn stand noch kein Map-Name im Bild.": "开局一分钟后画面中仍没有地图名称。",
    "Bilanz der Sitzung": "本次游戏数据",
    "Runden, Spielzeit und Kills, sobald du DBD beendest.": "关闭 DBD 后显示对局数、游戏时间和击杀。",
    "Match-Daten holen": "获取比赛数据",
    "Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind.": "当许多对局尚未与统计页面同步时。",
    "Match-Daten eingelesen": "比赛数据已读入",
    "Wie viele Matches dazukamen und dass die Datei gelöscht ist.": "新增了多少场比赛，以及文件已删除。",
    "Nur wenn DBD im Hintergrund ist": "仅当 DBD 在后台时",
    "Solange du im Spiel bist, bleibt es still.": "你在游戏中时保持安静。",
    "Meldung ausprobieren": "测试通知",
    "Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows.":
        "游戏中在右下角显示独立窗口，否则显示 Windows 通知。",
    "Aufnehmen mit": "录制方式",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm.": "OBS 选项更多，Fog Scout 不需要其他程序。",
    "Startet und stoppt von selbst.": "自动开始和停止。",
    "Ordner für Aufnahmen": "录像文件夹",
    "Ist er voll, gehen die ältesten Aufnahmen zuerst.": "满了之后先删除最旧的录像。",
    "Schon beim Laden beginnen": "加载时就开始",
    "Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm.": "一定能录到对局开头，也包括加载画面。",
    "Nach dem Ende weiter aufnehmen": "结束后继续录制",
    "So ist das Ergebnis noch zu sehen.": "这样还能看到结果。",
    "Sekunden davor mitspeichern": "同时保存之前的几秒",
    "Nimmt mit, was kurz vor der Aufnahme war.": "包含录制前不久的内容。",
    "Nur das DBD-Fenster": "仅 DBD 窗口",
    "Ohne Discord, Benachrichtigungen und andere Fenster.": "不含 Discord、通知和其他窗口。",
    "Overlay ins Video": "视频中的叠加层",
    "Wähle, was davon im Video zu sehen ist.": "选择视频中显示哪些部分。",
    "Stellt OBS ein, sobald DBD startet.": "DBD 启动后立即设置 OBS。",
    "Sofort-Clip mit F8": "按 F8 保存即时片段",
    "Speichert die letzten Sekunden als eigenes Video.": "将最后几秒保存为单独的视频。",
    "Editor-Projekte von selbst speichern": "自动保存编辑器项目",
    "Ausgeschaltet speichert nur Strg+S.": "关闭后只有 Ctrl+S 会保存。",
    "Farming-Runden getrennt ablegen": "单独存放刷分对局",
    "Behaltene Aufnahmen und solche mit einer Marke bleiben.": "已保留和带标记的录像不会删除。",
    "OBS mit DBD starten": "随 DBD 启动 OBS",
    "Falls es noch nicht läuft. OBS öffnet sich minimiert.": "如果尚未运行。OBS 会以最小化方式打开。",
    "Zwischenspeicher nur beim Spielen": "仅在游戏时使用回放缓存",
    "Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn.":
        "随 DBD 启动 OBS 回放缓存，之后停止。F8 需要它。",
    "Szene mit dem Spiel wechseln": "随游戏切换场景",
    "Zum Beispiel mit Kamera in der Lobby und ohne im Match.": "例如在大厅显示摄像头，比赛中不显示。",
    "Zugang zu OBS": "OBS 访问",
    "OBS mitstarten, Zwischenspeicher, Szenen wechseln": "启动 OBS、回放缓存、切换场景",
    "Abgleich": "同步",
    "Stats-Seite nach dem Spielen öffnen": "游戏结束后打开统计页面",
    "Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels.": "关闭 DBD 后获取最近 30 场比赛。游戏期间绝不会。",
    "Im Browser einrichten": "在浏览器中设置",
    "Einmal nötig, damit die Seite deine Matches speichert.": "只需一次，让页面保存你的比赛。",
    "Ohne Crossplay ist Farming": "关闭跨平台即为刷分",
    "Runden, bei denen Crossplay in der Lobby aus war.": "在大厅中关闭了跨平台的对局。",
    "Alle Runden auf diesem Server": "此服务器上的所有对局",
    "Zählen ebenfalls als Farming.": "同样算作刷分。",
    "Farming-Gegner": "刷分对手",
    "Rechtsklick auf einen Charakter unter Statistik › Gegner.": "在“统计 › 对手”中右键点击角色。",
    "Alle Matches neu holen": "重新获取所有比赛",
    "Die letzten 30, zum Beispiel nach einer Neuinstallation.": "最近 30 场，例如重新安装之后。",
    "Für die Fehlersuche: nur Feldnamen, keine Werte.": "用于排查问题：只有字段名，没有数值。",
    "Neu holen, Aufbau speichern": "重新获取、保存结构",
    "Nimmt deine Runden auf.": "录制你的对局。",
    "Zeigt in der Musikkarte, was als Nächstes kommt.": "在音乐卡片中显示接下来的歌曲。",
    "Lädt deine Clips hoch, Runden nur auf Wunsch.": "上传你的片段，对局仅在你需要时上传。",
    "Hilft in der Suche und in den Editoren, nur auf deinen Klick.": "在搜索和编辑器中提供帮助，仅在你点击时。",
    "Spielserver": "游戏服务器",
    "Welche Regionen DBD für dich nehmen darf, mit Ping.": "DBD 可为你使用哪些区域，附带延迟。",
    "Alle Tasten zurücksetzen": "重置所有按键",
    "Setzt alle auf die Belegung vom ersten Start.": "全部恢复为首次启动时的按键。",
    "Fragen und Ideen": "问题和建议",
    "Starten": "开始",
    "Jetzt suchen": "立即检查",
    "Sichern …": "备份…",
    "Wiederherstellen …": "恢复…",
    "Importieren …": "导入…",
    "Daten öffnen": "打开数据",
    "Karten öffnen": "打开地图",
    "Löschen …": "删除…",
    "Zurücksetzen …": "重置…",
    "{n} pro Sekunde": "每秒 {n} 次",
    "Testen": "测试",
    "Ändern …": "更改…",
    "Skript kopieren": "复制脚本",
    "Öffnen": "打开",
    "Meldungen": "通知",
    "Mit der Runde zu einer Datei verbinden": "与对局合并为一个文件",
    "Sonst liegt der Anfang als eigene Datei daneben.": "否则开头会作为单独的文件放在旁边。",
    "Im Video zeigen": "在视频中显示",
    "Aufnehmen": "录制",
    "Jede Quelle auf eigener Tonspur": "每个声源单独一条音轨",
    "So kannst du später im Clip-Editor zum Beispiel Discord ausschalten.": "这样之后可以在片段编辑器中关闭 Discord 等声音。",
    "Kurze Meldung zeigen": "显示简短通知",
    "Unten rechts, auch im Spiel, ohne Ton.": "在右下角，游戏中也显示，无声音。",
    "Zugang": "访问",
    "„Als nächstes“ zeigen": "显示“接下来播放”",
    "Unter oder neben dem laufenden Lied.": "在当前歌曲的下方或旁边。",
    "Einmal einrichten": "一次性设置",
    "Clips von selbst hochladen": "自动上传片段",
    "Wer sie sehen darf": "谁可以观看",
    "In Playlists einsortieren": "归入播放列表",
    "Danach einmal neu verbinden.": "之后需要重新连接一次。",
    "Dienst": "服务",
    "Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten.": "每个服务都有自己的密钥、模型和费用。",
    "Fragen in der Suche": "在搜索中提问",
    "Fragen zur Statistik": "关于统计的提问",
    "Vorschläge im Clip-Editor": "片段编辑器中的建议",
    "Dabei Standbilder mitschicken": "同时发送静帧",
    "Vorschläge im Bild-Editor": "图片编辑器中的建议",
    "Was gesendet wird": "发送的内容",
    "Kosten": "费用",
    "Alle im Gespräch müssen mit der Aufnahme einverstanden sein.": "通话中的所有人都必须同意录音。",
    "In Lobby und Menü": "在大厅和菜单中",
    "Dashboard öffnen": "打开控制台",
    "Trennen": "断开",
    "Datei laden …": "加载文件…",
    "Schlüssel (API-Key)": "密钥（API key）",
    "Übriger PC-Ton": "其他电脑声音",
    "Alles zusammen": "全部合在一起",
    "Ein": "开",
    "heute": "今天",
    "nichts": "无",
    "gestern": "昨天",
    "{n} von {total} Meldungen sind ein.": "{total} 个通知中已开启 {n} 个。",
    "Kostenlos und offen, ein Fan-Projekt.": "免费开源的粉丝项目。",
    "{used} belegt, {free} frei. Voll? Dann gehen die ältesten.": "已用 {used}，剩余 {free}。满了则删除最旧的。",
    "zuletzt {day}": "最近：{day}",
    "keine": "无",
    "ein": "开",
    "Maps werden von selbst erkannt.": "自动识别地图。",
    "Maps werden nicht von selbst erkannt.": "不自动识别地图。",
    "{n} fehlen": "{n} 未同步",
    "{n} offen": "{n} 局未定",
    "Noch keine offiziellen Match-Daten.": "还没有官方比赛数据。",
    "{n} von {total} Diensten verbunden, Spielserver: {words}.": "已连接 {n}/{total} 个服务，游戏服务器：{words}。",
    "{n} von {total} Diensten verbunden.": "已连接 {n}/{total} 个服务。",
    "{n} von {total} Hotkeys belegt, keiner doppelt.": "已设置 {n}/{total} 个快捷键，无重复。",
    "{n} von {total} Hotkeys belegt, {double} doppelt.": "已设置 {n}/{total} 个快捷键，{double} 个重复。",
    "Letzte Aufnahme": "最近的录像",
    "alles abgeglichen": "全部已同步",
    "{n} Runden seit dem letzten Abgleich.": "上次同步后有 {n} 局。",
    "Alle Runden sind abgeglichen.": "所有对局均已同步。",
    "Ohne": "无",
    "Belegt": "已设置",
    "Ohne Taste": "无按键",
    "Doppelt": "重复",
    "Nur solange DBD vorne ist": "仅当 DBD 在前台时",
    "Mehr dazu": "更多",
    "Zuklappen": "收起",
    "{n} geändert": "已更改 {n} 项",
    "In Einstellungen suchen": "在设置中搜索",
    "Zeigt nur, was du anders eingestellt hast als beim ersten Start": "只显示与首次启动不同的设置",
    "Weitere zeigen": "显示更多",
    "Suche": "搜索",
    "Geändert": "已更改",
    "{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.": "{n} 项设置，点击左侧可重新打开分区。",
    "Wofür": "用途",
    "Zustand": "状态",
    "Auf Standard: {value}": "恢复默认：{value}",
    "Deine Belegung": "你的按键",
    "Alles wie beim ersten Start.": "一切与首次启动时相同。",
    "Noch keine Aufnahme. Die nächste erscheint hier.": "还没有录像。下一个会显示在这里。",
    "Stand": "概况",
    "Anders als beim ersten Start": "与首次启动不同",
    "Runde": "对局",
    # the page "Einstellungen" (FSC-0118)
    "Programmstart": "启动",
    "Runden werden nicht aufgenommen.": "不录制对局。",
    "Jede Runde wird mit {name} aufgenommen, {size} frei.": "每一局都用 {name} 录制，剩余 {size}。",
    "Jede Runde wird mit {name} aufgenommen.": "每一局都用 {name} 录制。",
    "Fog Scout {version}, letzte Sicherung {day}.": "Fog Scout {version}，最近备份：{day}。",
    "Fog Scout {version}, noch keine Sicherung.": "Fog Scout {version}，还没有备份。",
    # FSC-0097: one rule for every streak
    "Serie {n}":
        "连胜 {n}",
    "{n} vom Bildschirm oder von Hand":
        "{n} 局来自屏幕或手动",
    "keine Killer-Runden mit Ergebnis":
        "没有带结果的杀手对局",
    "keine Survivor-Runden mit Ergebnis":
        "没有带结果的幸存者对局",
    "zählt nicht (von Hand)":
        "不计入（手动）",
    "wahrscheinlich {result}":
        "可能{result}",
    "{result} (laut Ergebnis)":
        "{result}（据结果画面）",
    # FSC-0097: the overview asks for an unclear result
    "1 Runde braucht dein Ergebnis":
        "1 局需要你填写结果",
    "{n} Runden brauchen dein Ergebnis":
        "{n} 局需要你填写结果",
    "Alle ansehen":
        "查看全部",
    "Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden.":
        "该局不计入任何连胜。可在“统计 → 最近对局”中更改。",
    "Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken.":
        "结果未保存，文件暂时被锁定。请再点一次。",
    "Ergebnis unbekannt":
        "结果未知",
    "Letzte Antwort zurückgenommen.":
        "已撤销上次的回答。",
    "Nein, gewonnen":
        "不对，赢了",
    "Nein, verloren":
        "不对，输了",
    "Nicht zählen":
        "不计入",
    "Nimmt deine letzte Antwort zurück: {round}":
        "撤销你上次的回答：{round}",
    "Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden.":
        "在“统计 → 最近对局”中标出所有未定的对局。",
    "Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt.":
        "在统计页面收录该局之前，连胜中将其计为胜利。",
    "Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt.":
        "在统计页面收录该局之前，连胜中将其计为失败。",
    "als gewonnen gezählt":
        "已计为胜利",
    "als verloren gezählt":
        "已计为失败",
    "wird nicht gezählt":
        "不计入",
    "gewonnen":
        "获胜",
    "verloren":
        "失败",
    "noch {n} offen":
        "还有 {n} 局未定",
    # FSC-0100: der Knopf
    "OBS einrichten":
        "设置 OBS",
    "obsproject.com öffnen":
        "打开 obsproject.com",
    "Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. Nur auf deinen Klick.":
        "在 OBS 中启用 WebSocket 服务器，并自动填入端口和密码。仅在你点击时执行。",
    "Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal geschlossen sein.":
        "Fog Scout 会在 OBS 中启用 WebSocket 服务器，并自动填入端口和密码。为此需要先关闭一次 OBS。",
    "Hört auf zu warten. Deine bisherigen Werte bleiben.":
        "停止等待。你之前的值保持不变。",
    "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.":
        "在浏览器中打开 OBS 的下载页面。Fog Scout 不会下载或安装任何内容。",
    # FSC-0100: kurze Pause
    "Einen Moment …":
        "请稍候 …",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken.":
        "浏览器中会打开 Tampermonkey 的标签页。在那里点击“安装”。",
    "Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 oder 3.":
        "浏览器只显示文字？说明没有安装 Tampermonkey，或开关未打开。请返回第 2 步或第 3 步。",
    "Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.":
        "不成功，或者打开的不是你用的浏览器？那就用“复制脚本”。",
    "Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.":
        "然后在 Tampermonkey 中删除旧脚本“DbD Map Scout – match export”，否则两个脚本都会保存。",
    "Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.":
        "无法打开页面。请使用“复制脚本”。",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.":
        "在浏览器中打开脚本，来自 Fog Scout 的 GitHub 页面。",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter Einstellungen → Match-Daten hilft weiter.":
        "浏览器中会打开 Tampermonkey 的标签页。在那里点击“安装”。如果浏览器只显示文字，说明没有安装 Tampermonkey，或用户脚本的开关未打开。设置 → 比赛数据中的指南可以帮助你。",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet sich nichts.":
        "在浏览器中打开脚本，来自 Fog Scout 的 GitHub 页面。随后 Tampermonkey 会询问你是否安装。Fog Scout 从不自行下载脚本。DBD 运行期间不会打开任何页面。",
    "Eine Station zurück (Pfeil nach links).":
        "返回上一站（左方向键）。",
    "Weiter (Eingabe oder Pfeil nach rechts).":
        "下一步（回车键或右方向键）。",
    "Beendet die Einführung (Esc).":
        "结束介绍（Esc）。",
    "Einführung geschlossen: Fehler an der Station {name}":
        "介绍已关闭：站点 {name} 出错",
    "Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.":
        "介绍：未找到站点 {name} 的目标，卡片显示在中间。",
    "Willkommen bei Fog Scout":
        "欢迎使用 Fog Scout",
    "In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts.":
        "大约两分钟，带你看看这个程序能为你做什么。你的设置不会有任何改变。",
    "Los geht’s":
        "开始吧",
    "Das meiste passiert von selbst":
        "大部分都会自动完成",
    "Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder aus. Hier siehst du, was gerade läuft.":
        "直接启动 DBD 即可。Fog Scout 会识别地图，在游戏中显示对应的地图图片，并在对局结束后隐藏。这里可以看到当前状态。",
    "Du bestimmst, was im Spiel erscheint":
        "游戏中显示什么由你决定",
    "In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben willst.":
        "在这一行中打开或关闭各个元素。用“排列”可以把它们移动到你想要的位置。",
    "Alle Karten zum Nachschauen":
        "随时查看所有地图",
    "Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene Kartenbilder hinzufügen.":
        "点击地图会打开大图。你可以收藏地图、写备注，也可以添加自己的地图图片。",
    "Starke Szene? Drück {key}":
        "精彩瞬间？按 {key}",
    "{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. {recording}":
        "{key} 会在录像中标记这个位置，也可以立即把最后几秒保存为片段。{recording}",
    "Starke Szene? Merk sie dir":
        "精彩瞬间？标记下来",
    "Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}":
        "一个按键就能在录像中标记这个位置，也可以立即把最后几秒保存为片段。目前还没有选择按键，可以在“设置 → 快捷键”中选择。{recording}",
    "Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.":
        "录像目前关闭，可以在“设置 → 录像”中开启。",
    "Fog Scout nimmt deine Runden selbst auf.":
        "Fog Scout 会自己录制你的对局。",
    "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.":
        "对局由 OBS 录制，Fog Scout 告诉它何时开始和结束。",
    "Clips schnell teilen":
        "快速分享片段",
    "Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du dafür nicht.":
        "用“快速分享”可以剪短片段、遮住名称并保存，不需要打开大编辑器。",
    "Sieh, wie es läuft":
        "看看战绩如何",
    "Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein.":
        "对局、地图、等待时间和连胜由 Fog Scout 自己统计。如需准确的击杀和逃脱，可以加入你的比赛数据，之后在“帮助”中设置。",
    "Nicht gefunden? Such danach":
        "找不到？搜一下",
    "Strg+F findet jede Einstellung, jede Seite und jede Map.":
        "按 Ctrl+F 可以找到每个设置、每个页面和每张地图。",
    "Das war’s schon":
        "就是这些",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die Match-Daten und das Handbuch. {pages}":
        "左下角的“帮助”可以随时重新开始这段介绍。那里还有比赛数据的说明和手册。{pages}",
    "Kurze Einführung":
        "简短介绍",
    "Hilfe":
        "帮助",
    "Einführung, Handbuch, Einrichtung und Kontakt.":
        "介绍、手册、设置向导和联系方式。",
    "Einführung starten":
        "开始介绍",
    "In rund zwei Minuten durch das Wichtigste.":
        "大约两分钟了解最重要的内容。",
    "Für genaue Kills, Escapes und Bloodpoints.":
        "用于准确的击杀、逃脱和血点。",
    "Einrichtung nochmals starten":
        "重新开始设置",
    "Sprache, Overlay, Hotkeys und mehr.":
        "语言、悬浮窗、快捷键等。",
    "Handbuch":
        "手册",
    "Alles im Einzelnen, auf GitHub im Browser.":
        "所有细节，在浏览器中打开 GitHub（英文）。",
    "Fragen, Fehler und Ideen.":
        "问题、错误和建议。",
    "Die Seite liess sich nicht öffnen. Hier findest du sie: {url}":
        "无法打开页面。地址：{url}",
    "Bewegung im Fenster":
        "窗口中的动画",
    "Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still.":
        "用于介绍中的小图和搜索的淡入。选“关”时一切静止不动。",
    "Wie Windows":
        "跟随 Windows",
    "An":
        "开",
    # FSC-0094: the last page of the setup and the overview's one card
    "Weiteres einrichten":
        "设置更多功能",
    "Alles hier ist freiwillig und geht auch später.":
        "这里的一切都是可选的，以后再设置也可以。",
    "Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin.":
        "用于准确的击杀、逃脱和血点。有指南一步步带你完成。",
    "Anleitung öffnen …":
        "打开指南…",
    "Öffnet die Anleitung für die Match-Daten.":
        "打开比赛数据的指南。",
    "Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein.":
        "自动录制每一局，用 OBS 或只用 Fog Scout。",
    "Auswählen …":
        "选择…",
    "Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.":
        "前往录制设置：用什么录、存到哪里、保留多少。",
    "Mit OBS verbinden …":
        "连接 OBS…",
    "Spotify, YouTube und ein KI-Dienst.":
        "Spotify、YouTube 和一个 AI 服务。",
    "Ansehen …":
        "查看…",
    "Zu den Diensten in den Einstellungen.":
        "前往设置中的服务。",
    "In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach Administratorrechten.":
        "DBD 在哪些地区寻找比赛。只有这一项会让 Windows 请求管理员权限。",
    "Regionen wählen …":
        "选择地区…",
    "Öffnet die Seite Server.":
        "打开“服务器”页面。",
    "Genaue Kills und Escapes":
        "准确的击杀和逃脱",
    "Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein paar Minuten.":
        "数据来自统计页面。指南会一步步带你设置，只需几分钟。",
    "Jetzt einrichten":
        "现在设置",
    "Nicht mehr zeigen":
        "不再显示",
    "Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“.":
        "此提示不会再出现。指南在“帮助”里。",
    "Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.":
        "此提示不会再出现。介绍在“帮助”里。",
    "Einführung fortsetzen?":
        "继续介绍？",
    "Es geht dort weiter, wo du aufgehört hast.":
        "从上次停下的地方继续。",
    "Weitermachen":
        "继续",
    "Zeigt die nächste Station der Einführung.":
        "显示介绍的下一站。",
    "Neu: kurze Einführung":
        "新功能：简短介绍",
    "In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts.":
        "大约两分钟了解最重要的内容。你的设置不会改变。",
    "Zeigen":
        "显示",
    "Startet die Einführung.":
        "开始介绍。",
    "Zieh es, wohin du willst":
        "拖到你想要的位置",
    "Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten rücken das gewählte Element genau zurecht.":
        "点击“排列”，然后在这里的预览中或直接在游戏里拖动元素。方向键可以精确微调所选元素。",
    "Schneller Platz, passende Grösse":
        "快速定位，大小合适",
    "Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du gleich dort ein.":
        "在“快速位置”中点一下，所选元素就会到位。大小和不透明度也在那里设置。",
    "Jedes Element, wie du es magst":
        "每个元素都随你心意",
    "Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, welche Zeilen du siehst.":
        "在上方选择一个元素，这里就会显示它自己的设置。例如系统数值要显示哪些行。",
    "Alles auf einmal, ohne Risiko":
        "一次排好，毫无风险",
    "Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück.":
        "预设会重新排列所有元素。如果不喜欢，“撤销”会恢复原来的样子。",
    "Schnell zur richtigen Karte":
        "快速找到正确的地图",
    "Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die zuletzt gespielten Maps oder einen Realm.":
        "输入几个字母就够了，按 Enter 会在游戏中显示第一个结果。旁边可以只看收藏、最近玩过的地图或某个领域。",
    "Deine Notiz spielt mit":
        "你的笔记陪你一起玩",
    "Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der Karte.":
        "打开一张地图，写下想记住的内容。下次在那里对局时，它会显示在游戏中的地图下方。",
    "Karten nach deinem Geschmack":
        "地图样式随你挑",
    "Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes Bild.":
        "在这里选择所有地图的样式。用页面底部的“添加地图图片…”可以使用你自己的图片。",
    "Nach der ersten Runde geht es los":
        "第一局之后就开始",
    "Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu.":
        "到时在这里一眼就能看出战况。“详情”会打开更多内容。",
    "Vom Überblick ins Detail":
        "从概览到详情",
    "„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder einen Killer zeigt nur diese Runden.":
        "“详情”会打开图表的更多内容，“概览”带你返回。点击一张地图或一名杀手，只显示那些对局。",
    "Nur die Runden, die du meinst":
        "只看你想看的对局",
    "Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region.":
        "时间范围和角色可以直接选择。“筛选”里还有更多，例如杀手、地图和区域。",
    "Deine Rekorde":
        "你的记录",
    "Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde.":
        "“记录”里有你最长的连胜、最好的一周和最长的一局。",
    "Noch mehr mit Match-Daten":
        "有了比赛数据，内容更多",
    "Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt durch.":
        "这样还能看到技能和血点。“帮助”→“设置比赛数据”会一步步带你完成。",
    "„{page}“ kurz vorstellen?":
        "简单介绍一下“{page}”？",
    "Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.":
        "一分钟了解本页最重要的内容。以后也可以在“帮助”中找到。",
    "Nicht jetzt":
        "现在不用",
    "Nie mehr fragen":
        "不再询问",
    "Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.":
        "在本页不再询问。介绍可以在“帮助”中找到。",
    "Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.":
        "在任何页面都不再询问。所有介绍都可以在“帮助”中找到。",
    "Einführung: {page}":
        "介绍：{page}",
    "Stellt die Seite „{page}“ kurz vor.":
        "简短介绍“{page}”页面。",
    "Schneiden auf der Zeitleiste":
        "在时间轴上剪辑",
    "Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den markierten Clip.":
        "拖动片段的开头或结尾即可缩短。“分割”在播放头处切开片段，“删除”移除标记的片段。",
    "Klick ins Bild":
        "点击画面",
    "Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort.":
        "点击空白处会打开菜单。打码框、文字、箭头或方框会正好放在那里。",
    "Abspielen, Anfang und Ende":
        "播放、开头和结尾",
    "Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir den ganzen Schnitt an.":
        "空格键用于播放和暂停。旁边可以设定片段从哪里开始、到哪里结束，还可以观看整个剪辑。",
    "Alles Weitere unter „Mehr“":
        "其他功能都在“更多”",
    "In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am schnellsten mit der Suche (Strg+F).":
        "右侧栏有“打码”“文字和缩放”和“声音”。其他功能都在“更多”中，用搜索（Ctrl+F）最快。",
    "Fertig? Dann exportieren":
        "完成了？那就导出",
    "Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ sichert nur das Projekt zum Weiterarbeiten.":
        "选择片段的用途，例如 Discord 或 YouTube，Fog Scout 会生成合适的视频。“保存”只保存项目，方便以后继续。",
    "Stellt den Editor in einer Minute vor.":
        "一分钟介绍编辑器。",
    "Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).":
        "一分钟了解最重要的内容。以后也可以在“键盘快捷键”（? 键）中找到。",
    "Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.":
        "在编辑器中不再询问。介绍可以在“键盘快捷键”（? 键）中找到。",
    "Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter „Hilfe“.":
        "任何地方都不再询问。这个介绍可以在“键盘快捷键”（? 键）中找到，其他介绍在主窗口的“帮助”中。",
    # FSC-0100: Fog Scout's own profile and scene collection in OBS
    "Einrichtung in OBS":
        "OBS 中的配置",
    "Einrichtung in OBS:":
        "OBS 中的配置：",
    "Meine Einrichtung behalten":
        "保留我的配置",
    "Eigenes Profil anlegen":
        "创建独立的配置文件",
    "Meine behalten":
        "保留我的",
    "Eigenes Profil":
        "独立配置文件",
    "Zurück zu meiner OBS-Einrichtung":
        "恢复我的 OBS 配置",
    "Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht.":
        "使用独立配置文件时，你的场景和设置保持不变。录制的是 DBD 窗口：请将 DBD 设为“窗口化全屏”，独占全屏下无法录制。",
    "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.":
        "下次点击“设置 OBS”时生效。独立配置文件“Fog Scout”有自己的场景集合。DBD 启动时 OBS 切换过去，之后再切回来，录制或直播期间绝不切换。",
    "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ bleibt in OBS liegen, löschen kannst du es dort.":
        "OBS 恢复使用之前的配置文件和场景集合。配置文件“Fog Scout”保留在 OBS 中，你可以在那里删除它。",
    "Richte das eigene Profil in OBS ein …":
        "正在 OBS 中设置独立配置文件…",
    "Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück.":
        "配置文件“Fog Scout”已设置好。DBD 启动时 OBS 会切换过去，之后再切回来。",
    "OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück.":
        "OBS 正在使用配置文件“Fog Scout”，DBD 结束后会切回来。",
    "Fog Scout hat OBS geöffnet": "Fog Scout 已打开 OBS",
    "Deine Runden werden aufgenommen.": "你的对局会被录制。",
    "OBS nutzt das Profil „Fog Scout“.":
        "OBS 使用配置文件“Fog Scout”。",
    "OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. Klicke danach noch einmal auf „OBS einrichten“.":
        "OBS 正在录制、直播或保留最后几秒。此时 Fog Scout 不会切换配置文件。之后请再次点击“设置 OBS”。",
    "Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein.":
        "你在 OBS 中自行切换了，因此保持不变。“设置 OBS”可重新启用独立配置文件。",
    "Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst.":
        "OBS 中已没有你之前的配置文件或场景集合。请在 OBS 中自行选择。",
    "Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an.":
        "OBS 中已没有配置文件“Fog Scout”。“设置 OBS”会重新创建它。",
    "Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert.":
        "无法设置独立配置文件。你在 OBS 中的配置没有变化。",
    "Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist.":
        "Fog Scout 无法记住你的配置，因此 OBS 保持原样。",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“.":
        "无法连接 OBS。请打开 OBS，然后再次点击“设置 OBS”。",
    "OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen.":
        "OBS 已恢复使用你的配置。配置文件“Fog Scout”保留在 OBS 中。",
    "In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung.":
        "OBS 中的回放缓存仍在运行。请在 OBS 中停止它，之后 OBS 会切回你的配置。",
    "Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.":
        "来源“{name}”不是窗口采集。请在 OBS 中将其重命名，之后 Fog Scout 会新建一个。",
    "OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist.":
        "OBS 不再录制且可连接后，会立即切回你的配置。",
    "Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“.":
        "只有用 OBS 录制时才有独立配置文件。请先选择“录制方式：OBS”。",
    # FSC-0100: OBS is somewhere else while ours is chosen
    "OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein.":
        "OBS 当前不在配置文件“Fog Scout”中。“设置 OBS”可重新启用它。",
    "Aufgenommen wird, was du in OBS selbst eingerichtet hast.":
        "录制的是你在 OBS 中自行设置的内容。",
    # FSC-0100: Fog Scout opens OBS itself
    "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.":
        "只更改 OBS 设置中的一项：启用 WebSocket 服务器。为此需要先关闭一次 OBS。之后 Fog Scout 会打开 OBS 并连接。",
    # FSC-0100: the guided set-up and its trial recording
    "Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein.":
        "在此端口上响应的不是 OBS。请点击“设置 OBS”，或手动填写端口。",
    "Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter.":
        "测试录制已变成正式录制，并继续进行。",
    "Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt.":
        "你还把 OBS 用于其他用途吗？使用独立的配置文件，你的场景和设置保持不变。",
    "Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner.":
        "录像驱动器几乎已满。请腾出空间或选择其他文件夹。",
    "Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein.":
        "密码与 OBS 不符。请点击“设置 OBS”，或手动填写密码。",
    "Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner.":
        "无法访问录像文件夹。请连接驱动器或选择其他文件夹。",
    "Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen.":
        "无法在 OBS 中设置声音，因此 Fog Scout 没有录制任何内容。",
    "Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner nächsten Runde.":
        "OBS 的回放缓存正在运行，测试录制可能会干扰它。Fog Scout 会改为检查你下一局的文件。",
    "Die Einrichtung läuft noch. Klicke danach noch einmal.":
        "设置仍在进行。请在完成后再次点击。",
    "Die Probe ging nicht. Mehr dazu steht im Log.":
        "测试录制失败。详情请查看日志。",
    "Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder.":
        "测试录像为空或无法读取。请在 OBS 的“设置 → 输出”中选择其他编码器。",
    "Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal.":
        "测试录像为黑屏。请将 DBD 设为“窗口化全屏”，然后再次点击。",
    "Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen.":
        "测试录制早已结束，OBS 现在正在录制其他内容。测试文件会保留。",
    "Die Probe wurde unterbrochen. Klicke noch einmal.":
        "测试录制已中断。请再次点击。",
    "Die Probeaufnahme läuft …":
        "正在进行测试录制…",
    "Die Probedatei bleibt liegen: {file}":
        "测试文件会保留：{file}",
    "Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "只有在这里启用后，才会录入 Discord 和你的麦克风。通话中的所有人都必须同意录制。",
    "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.":
        "一个窗口带你完成全部步骤：文件夹、声音、连接和测试录制。",
    "Es läuft gerade eine Aufnahme. Klicke danach noch einmal.":
        "正在录制。请在结束后再次点击。",
    "Fertig. OBS nimmt auf, Bild und Tonspuren sind da.":
        "完成。OBS 可以录制，画面和音轨都有。",
    "Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft.":
        "完成。OBS 可以录制。画面和游戏声音会在下次启动 DBD 时检查。",
    "Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Fog Scout 目前不使用 OBS 录制。请先选择“录制方式：OBS”。",
    "Fog Scout prüft die Probe …":
        "Fog Scout 正在检查测试录像…",
    "In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner.":
        "无法写入录像文件夹。请选择其他文件夹。",
    "In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“.":
        "测试录像缺少声音：{want} 条音轨中只有 {got} 条。请在 OBS 的“设置 → 输出”中检查音轨。",
    "Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird.":
        "请先点击“设置 OBS”，以创建独立的配置文件。",
    "Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port und Passwort hier eintragen und testen.":
        "仅在上述方法无效时手动操作：在 OBS 的“工具 → WebSocket 服务器设置”中启用服务器，在这里填写端口和密码并测试。",
    "OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht. Läuft sie in OBS noch, kannst du sie auch dort stoppen.":
        "OBS 不再响应。一旦恢复，Fog Scout 就会停止测试录制。如果它在 OBS 中仍在运行，你也可以在那里停止。",
    "In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal.":
        "你的 OBS 中有你自己添加的音频来源，可能会录下你的声音或 Discord：{names}。Fog Scout 不会将它们静音，在你的对局中也不会。如果没有问题，请再次点击。",
    "Mit eigenem Profil sind sie nie dabei.":
        "使用独立的配置文件时，它们绝不会被录入。",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal.":
        "无法连接 OBS。请打开 OBS，然后再次点击。",
    "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\nUnter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\nEmpfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme.":
        "由 OBS 录制，Fog Scout 在每局开始和结束时控制录制。\n在“连接 → OBS → 设置”中，一个窗口会带你完成全部步骤，最后进行一次测试录制。\n推荐：MKV 或混合 MP4 格式，使用窗口采集而不是游戏采集。",
    "OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt.":
        "OBS 可以录制。由于缺少 ffmpeg，无法检查测试录像。",
    "OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal.":
        "OBS 自己正在录制。请在 OBS 中结束录制，然后再次点击。",
    "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.":
        "OBS 最多录制五秒。Fog Scout 会检查该文件，然后将其删除。",
    "OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein.":
        "OBS 录制到了其他文件夹。请在 OBS 的“设置 → 输出”中设置你的录像文件夹。",
    "OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen.":
        "OBS 没有开始录制，通常是编码器的原因。请在 OBS 的“设置 → 输出”中选择其他编码器。",
    "OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal.":
        "OBS 正在直播或使用虚拟摄像头。请在结束后再次点击。",
    "Probe aufnehmen":
        "测试录制",
    "Schalte die Aufnahme ein und wähle, wohin die Videos kommen.":
        "启用录制，并选择视频的保存位置。",
    "Während einer Runde gibt es keine Probeaufnahme.":
        "对局进行时无法进行测试录制。",
    "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.":
        "“在 OBS 中设置声音”已关闭：测试会录制你自己在 OBS 中设置的内容，可能也包括你的麦克风。",
    # FSC-0094: the chapter of the recordings
    "OBS oder Fog Scout nimmt auf":
        "由 OBS 或 Fog Scout 录制",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden sein.":
        "OBS 选项更多，Fog Scout 不需要其他程序。可以在“设置 → 录像”中选择。如果你录制语音，例如来自 Discord 或你的麦克风，通话中的所有人都必须同意。",
    "Jede Runde zum Nachschauen":
        "每一局都能回看",
    "Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du wechselst zwischen Kacheln und Liste.":
        "点击一局，就会在这里的播放器中打开。筛选和排序能帮你查找，还可以在平铺和列表之间切换。",
    "Hier landen deine Clips":
        "你的片段都在这里",
    "Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden es sind, stellst du unter Einstellungen → Aufnahmen ein.":
        "用 {key} 保存的内容会进入“片段”选项卡，编辑器中的片段也一样。保存多少秒，可以在“设置 → 录像”中设定。",
    "Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten Sekunden speichert, wählst du unter Einstellungen → Hotkeys.":
        "你的所有片段都会进入“片段”选项卡，包括编辑器中的片段。想用一个按键立即保存最后几秒，可以在“设置 → 快捷键”中选择。",
    "Behalten, was dir wichtig ist":
        "保留你看重的对局",
    "Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein.":
        "空间不足时，Fog Scout 会删除旧的对局。在播放器中点亮星标（“保留”），这一局就会留下。最多占用多少空间，可以在“设置 → 录像”中设定。",
    # FSC-0135: an introduction for every page
    "Welche Map läuft gerade?":
        "现在是哪张地图？",
    "Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst du sie selbst.":
        "始终显示在最上方。如果没有识别出来，点“扫描”。用“选择地图…”可以自己选。",
    "Ist alles bereit?":
        "一切就绪了吗？",
    "Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst.":
        "识别、录制、电脑和服务器集中显示在这里。哪里出了问题，这里最先看到。",
    "Schnell ein und aus":
        "快速开关",
    "Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen.":
        "最重要的功能在这里直接开关，不用去设置里找。",
    "Dein Tag auf einen Blick":
        "今天一目了然",
    "Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs.":
        "Fog Scout 在这里统计你今天的对局。下面是最近的对局和电脑的数值。",
    "Wer hält länger durch?":
        "谁坚持得更久？",
    "Erklärung":
        "说明",
    "Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du „Seite wechseln“. Die längere Chase bekommt den Punkt.":
        "请先打开最上方的“游戏中”。“开始追逐”启动计时，被击倒后按“换另一方”。追逐时间更长的一方得分。",
    "Im Spiel mit Tasten":
        "在游戏里用按键",
    "Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen.":
        "点击按钮里的小框，再按下你的按键。这样不用离开 DBD 就能操作计时。",
    "Die Tafel im Spiel":
        "游戏里的记分牌",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier.":
        "最上方的“游戏中”开关用来打开它。位置、大小和不透明度在这里选择。",
    "Vier Timer, deine Wahl":
        "四个计时器，由你决定",
    "Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit.":
        "点击名称，选择它要计什么：解救保护、某个技能或你自己的时间。",
    "Ein Tastendruck genügt":
        "按一下就够了",
    "Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer.":
        "点击右侧的小框，再按下你的按键。最上方的“游戏中”打开时，它会启动计时器。",
    "Manches geht von selbst":
        "有些会自动进行",
    "Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die Hook-Stufen zeigen lassen.":
        "需要的话，有人从钩子上被救下时计时器会自动开始。玩杀手时还可以显示挂钩阶段。",
    "Die Timer im Spiel":
        "游戏里的计时器",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier.":
        "最上方的“游戏中”开关用来打开它们。位置、外观和大小在这里选择。",
    "Stell ein Team zusammen":
        "组一支队伍",
    "Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst du ihn oder nimmst ihn heraus.":
        "点击一个空格，在下面选择技能，双击即可放入。用右键可以复制或取出。",
    "Wer repariert mit wem?":
        "谁和谁一起修？",
    "Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator.":
        "点击“逃生者”旁边的字母可以把队伍分开。相同的字母表示同一台发电机。",
    "Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum Beispiel Heilen.":
        "技能按对结果的影响大小排序。在上面选择要算什么，例如治疗。",
    "Das Ergebnis":
        "结果",
    "Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den Unterschied.":
        "大数字会随每次更改重新计算。“留作比较”会记住当前状态，让你看到差别。",
    "Gute Builds behalten":
        "保留好配装",
    "„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück.":
        "“保存配装”会保存全部内容，“我的配装”可以取回。",
    "Wo soll DBD suchen?":
        "让 DBD 在哪里匹配？",
    "Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto länger kann die Suche dauern.":
        "每个方块上都有你的延迟。点击你想玩的地区。选得越少，匹配可能越久。",
    "Erst anwenden, dann gilt es":
        "应用之后才生效",
    "Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt.":
        "这时 Windows 会征求你的同意。之后重新启动 DBD，选择才会生效。",
    "Alles wieder wie vorher":
        "恢复原样",
    "„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen.":
        "“全部允许”会撤销选择。之后 DBD 又会在所有地区匹配。",
    "Nach Themen geordnet":
        "按主题整理",
    "Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist.":
        "在这里选择一个部分。空间足够时，旁边会直接显示当前的设置。",
    "Ein Wort genügt":
        "一个词就够了",
    "Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert hast.":
        "输入你要找的内容，只会留下符合的行。旁边的按钮显示你改过什么。",
    "Was hast du geändert?":
        "你改过什么？",
    "Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start.":
        "这个按钮只显示与首次启动时设置不同的行。",
    "Damit nichts verloren geht":
        "避免丢失",
    "„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen neuen PC. Aufnahmen und Clips sind nicht dabei.":
        "“备份…”把对局、比赛数据、设置和你自己的地图放进一个文件，例如换新电脑时使用。录像和片段不包含在内。",
    "Was Fog Scout gemacht hat":
        "Fog Scout 做了什么",
    "Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten.":
        "每次识别和每条消息都带时间列在这里，最新的在最下面。",
    "Nur das, was du suchst":
        "只看你要找的",
    "Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen.":
        "这些按钮只显示一类行，例如错误。旁边可以搜索某个词。",
    "Etwas klappt nicht?":
        "有什么不正常？",
    "„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest du unter „Hilfe“ → „Kontakt“.":
        "“复制诊断信息”会收集有助于查找问题的内容。把它粘贴到你的消息里，联系我们请看“帮助”→“联系方式”。",
    "Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.":
        "其他页面在第一次打开时会简短介绍自己，每次启动一个。",
    "Jede Seite hat dort auch eine eigene kurze Einführung.":
        "每个页面在那里也有自己的简短介绍。",
    "Verbinden": "连接",
    "Was ist neu": "新功能",
    "Die Neuerungen dieser Version und der früheren.": "此版本和以前版本的新内容。",
    "Ausserdem": "此外",
    "Frühere Versionen": "以前的版本",
    "Fog Scout {version} ist installiert": "Fog Scout {version} 已安装",
    "Später findest du das unter „Hilfe“.": "以后可在“帮助”中找到。",
    # FSC-0127: the sound of our own profile in OBS
    "In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter „Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus.":
        "OBS 中没有设置麦克风，所以录像里没有你的声音。请在 OBS 的“设置 → 音频 → 麦克风/辅助音频”中选择。",
    "„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.":
        "“其他桌面声音”也会录下 Discord，尽管“Discord”已关闭。",
    # FSC-0125
    "nur mit weiteren Survivorn am selben Generator": "仅当有其他逃生者在同一台发电机旁",
    "nach der Performance, solange sie wirkt": "演奏之后，效果持续期间",
    "nach einem Kick": "踢击之后",
    "an den drei Generatoren, die am nächsten beieinander stehen": "在彼此最靠近的三台发电机上",
    "nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung": "净化或祝福图腾之后，直到下次受伤",
    "nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung": "净化或祝福 Hex 图腾之后，直到下次受伤",
    "{s} s lang nach einem gemeinsam fertigen Generator": "共同修好一台发电机后持续 {s} 秒",
    "nur mit Great Skill Checks in Folge": "仅在连续完美检定时",
    "nach der Invocation im Keller": "在地下室完成召唤之后",
    "mit allen Tokens aus Truhen": "从箱子获得全部标记时",
    "mit allen Tokens aus Befreiungen": "从救人下钩获得全部标记时",
    "nur bei verfehlten Skill Checks": "仅在检定失败时",
    "nach der Performance, nur bei den anderen": "演奏之后，仅对其他人有效",
    "Bedingung: {what}": "条件：{what}",
    "Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken.":
        "选择希望改善的方面。数字表示所选技能中有几个在该处有效。",
    "Gilt immer.": "始终有效。",
    "Was die Perks tun": "技能说明",
    "Quellen und Regeln": "来源与规则",
    "Füllen": "填充",
    "Tauschen": "替换",
    "Eingesetzt ({n})": "已放入（{n}）",
    "Getauscht": "已替换",
    "{new} statt {old}": "用 {new} 代替 {old}",
    "Alle Annahmen": "全部假设",
    "{name} spart am meisten: {t}.": "{name} 节省最多：{t}。",
    "{name} hilft am meisten: {t}.": "{name} 帮助最大：{t}。",
    "Keiner der gewählten Perks hilft hier.": "所选技能在此处都没有帮助。",
    "Der Killer kostet {t}, das meiste durch {what}.": "杀手耗时 {t}，主要来自{what}。",
    "Der Killer kostet {t}.": "杀手耗时 {t}。",
    "{name} bremst am meisten: {t}.": "{name} 妨碍最大：{t}。",
    "Freie Perk-Plätze beim Killer: {n}.": "杀手的空技能格：{n}。",
    "Freie Perk-Plätze bei den Survivorn: {n}.": "逃生者的空技能格：{n}。",
    "Annahmen, die dieses Ergebnis am meisten ändern": "对此结果影响最大的假设",
    "So viele Builds zählen mit.": "计入这么多套配装。",
    "Setzt die Builds zurück auf den Stand davor.": "将配装恢复到之前的状态。",
    "Freie Plätze des Killers füllen ({n})": "填充杀手的空格（{n}）",
    "{name} bringt hier wenig": "{name} 在此处作用很小",
    "gerechnet mit {n} ({what})": "按 {n} 计算（{what}）",
    "den Kick an jedem Generator": "对每台发电机的踢击",
    "die {n} Kicks an jedem Generator": "对每台发电机的 {n} 次踢击",
    "Ohne Wirkung auf „{area}“": "对“{area}”无效",
    "Sie wirken anderswo.": "它们在别处有效。",
    "Nicht berechnet": "未计算",
    "Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl.": "不影响速度或时间，或没有可靠的数值。",
    "ändert hier nichts": "此处没有变化",
    "Freie Survivor-Plätze füllen ({n})": "填充逃生者的空格（{n}）",
    "Freie Plätze von Survivor {i} füllen ({n})": "填充逃生者 {i} 的空格（{n}）",
    "{name} zählt nur halb": "{name} 只计一半",
    "{name} zählt nur zu {p} %": "{name} 只计 {p} %",
    "{name} ist der grössere Bonus.": "{name} 是更大的加成。",
    "Setzt {new} an die Stelle von {old} bei {who}.": "将{who}的 {old} 换成 {new}。",
    "{name} wirkt hier nicht": "{name} 在此处无效",
    "Öffnet den Bereich „{area}“.": "打开“{area}”。",
    "zählt hier nur zu {p} %": "此处只计 {p} %",
    "So viele der gewählten Perks wirken hier: {n}": "在此处有效的所选技能：{n}",
    "Mit {v}: {t} schneller": "设为 {v}：快 {t}",
    "Mit {v}: {t} langsamer": "设为 {v}：慢 {t}",
    "Gute Perks für „{area}“: {a} wird {b}.": "适合“{area}”的好技能：{a} 变为 {b}。",
    "Es wirkt bei „{area}“: {row} {b} statt {a}.": "它对“{area}”有效：{row} {b}，而非 {a}。",
    "Rechnet …": "正在计算……",
    "Für diese Builds gibt es hier nichts vorzuschlagen.": "对这些配装没有可建议的内容。",
    "Für die freien Plätze gibt es hier keinen Perk, der hilft.": "这里没有对空格有帮助的技能。",
    "{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.":
        "{who} 已没有空格。请选择另一名逃生者的空格。",
    "{name} stattdessen: {a} wird {b}.": "换成 {name}：{a} 变为 {b}。",
    "Setzt diese Perks ein:": "放入以下技能：",
    "Nur was hier wirkt": "仅显示此处有效的",
    "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.":
        "在下方打开全部假设：检定、踢击、路程、收益递减和示例。再次点击即可关闭。",
    "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.":
        "在下方打开包含全部结果的表格，旁边是已保留的比较。再次点击即可关闭。",
    "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.":
        "在下方打开每个数字的构成：来源、数值、权重和条件。再次点击即可关闭。",
    "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.":
        "在下方打开所选技能中对发电机有效者的说明。再次点击即可关闭。",
    "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.":
        "在下方显示双方下一个最有帮助的单个技能。再次点击即可关闭。",
    "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.":
        "在下方打开随机功能：随机杀手或随机技能。再次点击即可关闭。",
    "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.":
        "在下方显示数值来源和计算规则。再次点击即可关闭。",
    'ein gemerkter Kasten ist nicht lesbar':
        '有一个记住的框无法读取',
    'die Bildgrösse ist nicht bekannt':
        '画面尺寸未知',
    'auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden':
        '画面中可见内容太少，无法找到游戏区域',
    'die Spielfläche liegt nicht in der Mitte des Bilds':
        '游戏区域不在画面正中',
    'die Spielfläche ist sehr klein':
        '游戏区域非常小',
    'ffmpeg konnte das Bild nicht lesen':
        'ffmpeg 无法读取画面',
    'ffmpeg konnte das Bild nicht verdecken':
        'ffmpeg 无法遮住画面',
    'die Festplatte ist voll':
        '磁盘已满',
    'Namen liessen sich nicht verdecken: {why}':
        '无法遮住名称：{why}',
    'Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen':
        '无法遮住名称：{why}。请在片段编辑器中用自己的框导出该视频',
    'wartet, bis DBD geschlossen ist (Namen verdecken)':
        '等待 DBD 关闭（遮住名称）',
    'zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen':
        '{drive} 空间不足，无法存放遮住名称的副本',
    'YouTube: bereitet den Upload vor (Namen verdecken)':
        'YouTube：正在准备上传（遮住名称）',
    'Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind.':
        '只要还有 YouTube 上传在等待，“遮住名称”和记住的框也保持现在的设置。',
    '{a} bis {b}':
        '{a} 至 {b}',
    'Verdeckt hochladen':
        '遮住名称后上传',
    'Runde auf YouTube hochladen':
        '将对局上传到 YouTube',
    'Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.':
        '也适用于 YouTube 上传：幸存者列表、顶部中间的名称以及你的框。',
    'Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.':
        '对局会以遮住名称的形式上传。结算画面和大厅中的名称仍然可以看到。',
    '„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.':
        '“遮住名称”已开启。上传前，Fog Scout 会制作一份副本，遮住幸存者列表、顶部中间的名称以及你的框。\n\n大约需要 {minutes} 分钟，仅在 DBD 关闭时进行。副本大约 {size} GB，上传后会删除。\n\n结算界面和大厅中的名称仍然可读。如果不想让人看到，请先剪掉这些部分。',
    # FSC-0130: a preview slower than real time
    "Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip und lade ihn selbst hoch.":
        "未上传：{file} 中的名称可能仍可辨认。请检查该片段后自行上传。",
    "Die Survivor-Liste und der Name oben sind darin verdeckt.":
        "其中的幸存者列表和顶部名称已被遮住。",
    "Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.":
        "速度跟不上实时播放：画面会以较慢的速度无声继续，导出不受影响。",
    "Standard von Windows":
        "Windows 默认",
    "{name} (nicht angeschlossen)":
        "{name}（未连接）",
    "Welches Mikrofon":
        "使用哪个麦克风",
    "Ein Wechsel gilt sofort, auch mitten in der Aufnahme.":
        "更改立即生效，录制过程中也一样。",
    "{what} (nach dem Spiel)":
        "{what}（游戏结束后）",
    "wartet auf YouTube":
        "等待上传 YouTube",
    "lädt hoch, {pct} %":
        "正在上传，{pct}%",
    "{n} Videos warten":
        "{n} 个视频等待中",
    "1 Video wartet":
        "1 个视频等待中",
    "Nimmt das Video aus der Warteschlange. Die Datei bleibt.":
        "将视频移出队列，文件会保留。",
    "YouTube-Einstellungen":
        "YouTube 设置",
    "ist auf YouTube, die Playlist fehlt noch":
        "已在 YouTube 上，尚未加入播放列表",
    "wartet, bis sein Aufnahmeordner wieder gewählt ist":
        "等待重新选择其录像文件夹",
    "wartet":
        "等待中",
    "Namen werden verdeckt":
        "名称将被遮住",
    "Export läuft weiter": "导出仍在继续",
    "Der Clip wird auch ohne das Fenster fertig: {files}": "关闭窗口后片段仍会完成：{files}",
    "Hier stehen deine Clips und Runden, bis sie auf YouTube sind.": "你的片段和对局会显示在这里，直到上传到 YouTube。",
    "Kein Video wartet":
        "没有等待中的视频",
    "Jetzt hochladen":
        "立即上传",
    "kommt gleich dran":
        "即将开始",
    "Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann deinen Ping erhöhen und etwas Leistung kosten.":
        "只立即上传这个视频，在大厅和对局中也会上传。这可能会提高延迟，并占用少量性能。",
    "Hält diesen Upload an, bis Lobby und Runde vorbei sind.":
        "暂停此上传，直到大厅和对局结束。",
    "Während einer Runde lädt Fog Scout nur hoch, was du selbst startest.":
        "对局进行时，Fog Scout 只上传你自己启动的视频。",
    "Rechner zurückgesetzt":
        "计算器已重置",
    "Alle Builds sind leer, die Annahmen stehen auf den Startwerten.":
        "所有配装已清空，假设已恢复为初始值。",
    "{name} kopieren":
        "复制：{name}",
    "{name} einfügen":
        "粘贴：{name}",
    "{name} eingefügt.":
        "已粘贴：{name}。",
    "Einfügen":
        "粘贴",
    "Ganzen Build kopieren":
        "复制整套配装",
    "Build von Survivor {n}":
        "逃生者 {n} 的配装",
    "Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V.":
        "复制整套配装。单个技能：右键或 Ctrl+C，用 Ctrl+V 粘贴。",
    "{name} kopiert.": "已复制：{name}。",
    "Fünf Generatoren, wie aufgeteilt": "五台发电机，按分组",
    "fünf, wie aufgeteilt": "五台，按分组",
    "Ein Generator, allein": "一台发电机，单独",
    "ein Generator, allein": "一台发电机，单独",
    "ein Generator, zu {n}.": "一台发电机，{n} 人",
    "An getrennten Generatoren: {groups}.": "分别在不同的发电机：{groups}。",
    "Repariert mit {names}": "与{names}一起修理",
    "Generator {letter}": "发电机 {letter}",
    "Klick: wer mit wem repariert.": "点击：选择谁和谁一起修理。",
    "Team aufteilen: {how}": "分组：{how}",
    "Alle zusammen": "所有人一起",
    "Jeder allein": "各自单独",
    "Ohne {name} zählt {other} mehr: {a} % statt {b} %.": "没有 {name} 时，{other} 的计入比例更高：{a} %，而不是 {b} %。",
    "Reihenfolge – das Stärkste zählt ganz:": "顺序 – 最强的全额计入：",
    "allein": "单独",
    "Repariert allein": "单独修理",
    # FSC-0132: a folder of their own for farming rounds
    "Farming-Laufwerk nicht angeschlossen.":
        "刷分录像驱动器未连接。",
    "Farming: {size} frei":
        "刷分：剩余 {size}",
    "Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "刷分录像驱动器未连接。刷分对局会先留在普通录像文件夹，之后再移动。",
    "Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.":
        "刷分录像驱动器空间不足，{file} 暂时留在普通录像文件夹。",
    "Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.":
        "普通录像文件夹空间不足，{file} 暂时留在刷分文件夹。",
    "{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.":
        "{file} 对刷分录像驱动器来说太大（FAT32：每个文件最多 4 GB），会留在原处。",
    "{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.":
        "无法移动 {file}，它会留在原处。Fog Scout 下次启动后会再试。",
    "Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das Laufwerk, nicht der Buchstabe.":
        "刷分对局会存到这个文件夹，也可以在另一个硬盘上。对局结束后，Fog Scout 会把录像复制过去，检查副本，然后才删除原文件。以前的刷分对局留在原处。记住的是驱动器本身，而不是盘符。",
    "Ordner für Farming-Runden wählen …":
        "选择刷分对局文件夹 …",
    "Zurück zum Unterordner":
        "恢复为子文件夹",
    "Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden wieder in den Unterordner „Farming“.":
        "这原本是刷分对局的文件夹。现在所有对局都存到这里，刷分对局重新存入子文件夹“Farming”。",
    "Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.":
        "录像文件夹和刷分对局文件夹不能互相包含。请选择其他文件夹。",
    "Ordner für Farming-Runden":
        "刷分对局文件夹",
    "Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und bleiben im normalen Aufnahmeordner.":
        "此驱动器的格式为 FAT32。4 GB 及以上的对局无法存入，会留在普通录像文件夹。",
    "Ordner für Farming-Runden gewählt.":
        "已选择刷分对局文件夹。",
    "Farming-Runden kommen wieder in den Unterordner.":
        "刷分对局重新存入子文件夹。",
    "Nicht zwischen den normalen Runden.":
        "不与普通对局混在一起。",
    "Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "刷分对局重新存入录像文件夹的子文件夹“Farming”。单独文件夹里的录像留在原处，也仍在列表中。",
    # FSC-0133: a folder of their own for clips
    "Clip-Laufwerk nicht angeschlossen.":
        "片段驱动器未连接。",
    "Warte auf das Clip-Laufwerk …":
        "正在等待片段驱动器 …",
    "Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.":
        "片段驱动器未连接。{file} 现在位于普通录像文件夹的“Clips”中。",
    "Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.":
        "片段驱动器未连接。它们现在位于普通录像文件夹的“Clips”中。",
    "das Fenster wurde vorher geschlossen":
        "窗口已提前关闭",
    "Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "片段驱动器未连接。即时片段会先留在普通录像文件夹，之后再移动。",
    "{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.":
        "无法将 {file} 移到片段文件夹，它会留在普通录像文件夹。",
    "Ordner für Clips":
        "片段文件夹",
    "Im Aufnahmeordner unter „Clips“.":
        "在录像文件夹的“Clips”中。",
    "Ordner für Clips wählen …":
        "选择片段文件夹 …",
    "Zurück zum Aufnahmeordner":
        "恢复为录像文件夹",
    "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen neue Clips in den Aufnahmeordner.":
        "新的片段、拼接和静态图片会存到这个文件夹的子文件夹“Clips”中，也可以在另一个硬盘上。即时片段（F8）在对局结束后移过去。以前的片段留在原处，也仍在列表中。如果驱动器不在，新片段会存到录像文件夹。",
    "Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "片段重新存入录像文件夹的子文件夹“Clips”。单独文件夹里的片段留在原处，也仍在列表中。",
    "Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.":
        "这与片段文件夹重叠：其中的视频会重复或错误地列出。请选择其他文件夹。",
    "Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. Wähle einen anderen Ordner.":
        "该文件夹与录像文件夹或刷分对局文件夹重叠。请选择其他文件夹。",
    "Ordner für Clips gewählt.":
        "已选择片段文件夹。",
    "Clips kommen wieder in den Aufnahmeordner.":
        "片段重新存入录像文件夹。",
    # a video cut off on its way is named as what it is
    "das Video ist unvollständig, es endet früher, als die Datei angibt":
        "视频不完整，比文件标明的时长更早结束",
    # FSC-0100: a trial recording in which nothing of the game was heard
    "Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“.":
        "完成。OBS 可以录制，但测试录制中听不到游戏声音。可能 DBD 当时正好没有声音，例如在后台运行。如果你的录像里也没有声音，请在“连接 → OBS”中检查。",
    'Aufnahmen löschen ({n})': '删除录像（{n}）',
    'Clips löschen ({n})': '删除片段（{n}）',
    'Diese {n} Dateien von der Platte löschen?': '要从驱动器中删除这 {n} 个文件吗？',
    'Löscht alles Markierte von der Platte – nach Rückfrage.': '询问后，从驱动器中删除所有选中的文件。',
    # FSC-0081: "Minimal / Alles" in the window
    "Umfang":
        "功能范围",
    "Minimal":
        "精简",
    "„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout dabei nicht aus dem Bild.":
        "“精简”在游戏中只显示地图、地图名称和对局时间，也可以选择显示配装。对局仍会计数，已设置的比赛数据仍会读取。此时不会从画面读取分数和结果。",
    "die Datei ist noch in einem Programm geöffnet":
        "文件仍被某个程序打开",
    "verdeckt nichts":
        "没有遮住任何内容",
    "Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. Deine Daten bleiben.":
        "已隐藏：统计、录像、计算器、1v1、计时器以及悬浮窗的其他部分。只有选择了区域时才保留“服务器”。你的数据会保留。",
    "Umstellen unter Einstellungen → Allgemein → Umfang.":
        "可在“设置 → 常规 → 功能范围”中切换。",
    "Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.":
        "随时可以切换：在“概览”页面顶部，或在“设置 → 常规 → 功能范围”中。",
    "„{page}“ gibt es nur bei „Alles“.":
        "“{page}”仅在“全部”中提供。",
    "Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.":
        "对局和录制结束后切换。",
    "Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.":
        "无法切换功能范围。一切保持原样。",
    "Karte zeigen":
        "显示地图",
    "Rundenzeit zeigen":
        "显示对局时间",
    "Status und aktuelle Map auf einen Blick":
        "状态和当前地图一览",
    "{place}, Grösse {size} %, Deckkraft {opacity} %":
        "{place}，大小 {size}%，不透明度 {opacity}%",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.":
        "你对这张地图的备注，输入时即保存。留空 = 无备注。",
    "Gilt für alle Maps.":
        "适用于所有地图。",
    "Nur bei „Alles“":
        "仅限“全部”",
    "Wie viel soll Fog Scout zeigen?":
        "Fog Scout 应显示多少内容？",
    "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.":
        "只有地图、地图名称和对局时间。可以另外开启配装。",
    "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.":
        "还有统计、录像、计算器、计时器、1v1、服务器以及游戏中的更多内容。",
    "Ohne Auswahl bleibt es bei „Alles“.":
        "不选择则保持“全部”。",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.":
        "Fog Scout 可以随 Windows 启动，并在通知区域（时钟旁边）静静等待，直到 DBD 运行。",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}":
        "左下角的“帮助”可以随时重新开始这段介绍。那里还有手册。{pages}",
    "Namen verdecken":
        "遮住名称",
    "Nur eine Tonspur nehmen":
        "只保留一条音轨",
    "In die Playlist":
        "加入播放列表",
    "ist auf YouTube":
        "已在 YouTube 上",
    "fertig":
        "完成",
    "Speicherorte":
        "保存位置",
    "Jeder Ordner kann auf einer anderen Festplatte liegen.":
        "每个文件夹都可以放在不同的驱动器上。",
    "Im Unterordner „Farming“, wenn du sie unten getrennt ablegst.":
        "位于子文件夹“Farming”中（需在下方启用单独存放）。",
    "Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.":
        "这已经是默认位置：{path}\n\n如需其他位置，请选择录像文件夹以外的文件夹。",
    "Eigenes Dateifenster":
        "使用自带的文件窗口",
    "Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht.":
        "仅当 Windows 的保存或选择窗口出现问题时才需要。",
    "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner wählst. Mit Administratorrechten nimmt es immer das eigene.":
        "保存文件或选择文件夹时，Fog Scout 使用自带的窗口，而不是 Windows 的窗口。以管理员权限运行时始终使用自带的窗口。",
}
