"""Russian texts (1.47): the German text of the code is the key, as in i18n_en.EN – a text missing here
shows in English (i18n.table). Made from the English texts; tests/test_i18n.py checks keys and placeholders."""
T = {
    'Alle Regionen dieses Kontinents auswählen oder abwählen': 'Выбрать или снять выбор со всех регионов этого континента',
    'wird erlaubt': 'будет разрешён',
    'wird gesperrt': 'будет заблокирован',
    'erlaubt': 'разрешён',
    'Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\nKurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden.':
        'Fog Scout уже запущен, но не отвечает (или как раз закрывается).\n\nПодождите немного и запустите снова. Если не поможет: завершите «{exe}» (Fog Scout) в Диспетчере задач на вкладке «Подробности».',
    'Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\nIm Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu starten.':
        'Не удалось перезапустить Fog Scout: старая копия ещё работает в фоне.\n\nЗавершите «{exe}» (Fog Scout) в Диспетчере задач на вкладке «Подробности» и запустите программу снова.',
    'Start fehlgeschlagen:':
        'Ошибка запуска:',
    'Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt unverändert.':
        'До сих пор Fog Scout запускался через start.bat:\n{folder}\n\nПеренести настройки, раунды, данные матчей, резервные копии и свои изображения карт в установленную версию? Старая папка останется без изменений.',
    'Übernahme fehlgeschlagen: {error}':
        'Перенос не удался: {error}',
    'Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv.':
        'Не Windows: поиск окна, горячие клавиши и прозрачность для кликов работают только в Windows.',
    'Bereit. {n} Maps geladen, Spielsprachen: {langs}.':
        'Готово. Загружено карт: {n}, языки игры: {langs}.',
    'Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik im Spiel sind ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite Overlay.':
        'Экран {w}×{h} без чёрных полос рядом с картинкой игры: системные данные, «Сегодня» и музыка в игре выключены (иначе они лежали бы на картинке игры) — включите их на странице «Оверлей».',
    'Automatisch (Windows-Sprache)':
        'Автоматически (язык Windows)',
    'Erkennung':
        'Распознавание',
    'Overlay':
        'Оверлей',
    'System':
        'Система',
    'Fehler':
        'Ошибка',
    'automatisch':
        'автоматически',
    'oben links':
        'вверху слева',
    'oben rechts':
        'вверху справа',
    'unten links':
        'внизу слева',
    'unten rechts':
        'внизу справа',
    'eigene Position':
        'своя позиция',
    'Karte ein/aus':
        'Карта вкл./выкл.',
    'Layout-Variante':
        'Вариант раскладки',
    'Bildschirm scannen':
        'Сканировать экран',
    'Vorherige Map':
        'Предыдущая карта',
    'Nächste Map':
        'Следующая карта',
    'Grösser':
        'Крупнее',
    'Kleiner':
        'Мельче',
    'Mit Maus verschieben':
        'Двигать мышью',
    'Noch keine Map':
        'Карты ещё нет',
    'Karte ausblenden':
        'Скрыть карту',
    'Karte einblenden':
        'Показать карту',
    'Scannen':
        'Сканировать',
    'Overlay testen':
        'Тест оверлея',
    'Test beenden':
        'Завершить тест',
    'Bild hinzufügen …':
        'Добавить изображение…',
    'Zuordnen …':
        'Назначить…',
    'Server':
        'Сервер',
    'Einstellungen':
        'Настройки',
    'Layout {n} von {total}':
        'Раскладка {n} из {total}',
    '(unsicher)':
        '(неуверенно)',
    'manuell gewählt':
        'выбрано вручную',
    'per Scan gefunden':
        'найдено сканированием',
    'Letzte Runde: {time}':
        'Последний раунд: {time}',
    'Unbekannte Map gelesen: „{text}“':
        'Прочитана неизвестная карта: «{text}»',
    'Im Menü – Karte pausiert ({map})':
        'В меню — карта на паузе ({map})',
    'Runde vorbei – wartet auf das nächste Match':
        'Раунд окончен — ожидание следующего матча',
    'Karte ausgeblendet ({map})':
        'Карта скрыта ({map})',
    'Wartet auf DBD':
        'Ожидание DBD',
    'DBD läuft – automatische Erkennung ist aus (Map von Hand wählen)':
        'DBD запущена — автоматическое распознавание выключено (выберите карту вручную)',
    'Wartet auf das nächste Match':
        'Ожидание следующего матча',
    'Simulation – wartet auf das Map-Banner':
        'Симуляция — ожидание баннера карты',
    'Im Match: {map}':
        'В матче: {map}',
    'Karte eingeblendet':
        'Карта показана',
    'Kartenbild hinzufügen …':
        'Добавить изображение карты…',
    'eigenes Bild für eine Map (Hintergrund wird entfernt)':
        'своё изображение для карты (фон удаляется)',
    'Eigene Bilder':
        'Свои изображения',
    'Position':
        'Позиция',
    'Zurücksetzen':
        'Сбросить',
    'Horizontal':
        'По горизонтали',
    'Vertikal':
        'По вертикали',
    'Fertig':
        'Готово',
    '0 % = links/oben, 100 % = rechts/unten':
        '0 % = слева/сверху, 100 % = справа/снизу',
    'Karte im schwarzen Rand halten':
        'Держать карту в чёрной полосе',
    'Darstellung':
        'Внешний вид',
    'Grösse':
        'Размер',
    'Karte im Overlay eingeblendet.':
        'Карта показана в оверлее.',
    'Karte im Overlay aus – es werden nur Timer, Ort und Ping angezeigt.':
        'Карта в оверлее выключена — показываются только таймер, место и пинг.',
    'nichts anzuzeigen':
        'нечего показывать',
    'Für diese Map zurücksetzen':
        'Сбросить для этой карты',
    'eigene Grösse {n} % (Hotkeys/Strg+Mausrad)':
        'свой размер {n} % (горячие клавиши/Ctrl+колесо)',
    'gedreht um {deg}°':
        'повёрнуто на {deg}°',
    'Killer':
        'Убийца',
    'Survivor':
        'Выживший',
    'Rolle':
        'Роль',
    'Rolle: {role}':
        'Роль: {role}',
    'Alle Rollen':
        'Все роли',
    'Custom Game':
        'Своя игра',
    'Custom Games':
        'Свои игры',
    'Farming':
        'Фарм',
    'Stil':
        'Стиль',
    'Original':
        'Оригинал',
    'Dunkel':
        'Тёмный',
    'Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.':
        'Карты с фиолетовым полом, как в поставке — действует и в игре.',
    'Klassisch':
        'Классика',
    'Glas-Karten':
        'Стеклянные карточки',
    'Chips & Icons':
        'Чипы и значки',
    'Minimal Line':
        'Минимальная линия',
    'SYSTEM':
        'СИСТЕМА',
    'Farming an/aus':
        'Фарм вкл./выкл.',
    'Farming-Runden':
        'Фарм-раунды',
    'Runden ohne Crossplay als Farming zählen':
        'Считать раунды без кроссплея фармом',
    'Alle Runden auf':
        'Все раунды на',
    'Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter „Letzte Runden“.':
        'Фарм-раунды учитываются в статистике, «Скрыть фарм» их исключает. Fog Scout узнаёт их по выключенному кроссплею или по выбранному региону. Отдельные раунды меняются в «Последние раунды».',
    '{map} ({when}) zählt jetzt als Farming-Runde.':
        '{map} ({when}) теперь считается фарм-раундом.',
    '{map} ({when}) zählt wieder als normale Runde.':
        '{map} ({when}) снова считается обычным раундом.',
    'Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.':
        'Примечание: раунды в регионе {region} по настройке по-прежнему считаются фармом.',
    'Crossplay war aus – die Runde zählt als Farming-Runde.':
        'Кроссплей был выключен — раунд считается фарм-раундом.',
    'Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt.':
        'Кроссплей был выключен, лобби выглядело как своя игра — раунд будет считаться фарм-раундом, как только страница статистики покажет его как публичный матч.',
    '{off} von {n} Blicken mit Kreuz':
        'с крестом: {off} из {n} проверок',
    'letzter Blick':
        'последняя проверка',
    'Crossplay ist aus ({looks}) – die nächste Runde zählt als Farming-Runde.':
        'Кроссплей выключен ({looks}) — следующий раунд считается фарм-раундом.',
    'Crossplay ist an ({looks}) – keine Farming-Runde.':
        'Кроссплей включён ({looks}) — не фарм-раунд.',
    'Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ mit „Farming an/aus“ korrigierbar).':
        'Распознано как своя игра — раунд не считается фармом (исправить можно в «Последних раундах» кнопкой «Фарм вкл./выкл.»).',
    'Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.':
        'Нет лобби для этого раунда ({why}) — он не считается фармом.',
    'Lobby zu alt':
        'лобби слишком старое',
    'Lobby nicht gesehen':
        'лобби не замечено',
    'Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden zählen überall mit, bis „Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie immer. Runden auf der Farming-Region (Einstellungen → Match-Daten) bleiben Farming.':
        'Считать этот раунд фарм-раундом или снова обычным — фарм-раунды учитываются везде, пока «Скрыть фарм» их не исключит; вкладка «Фарм» всегда их показывает. Раунды в регионе фарма (Настройки → Данные матчей) остаются фармом.',
    'Farming ausblenden':
        'Скрыть фарм',
    'An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, Aufnahmen und Clips draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere Runde. Der Reiter Statistik → Farming zeigt sie immer.':
        'Вкл.: фарм-раунды (кроссплей выключен, регион фарма, партнёры по фарму) не попадают в статистику, записи и клипы — один переключатель для всех трёх. Выкл.: они учитываются как любой другой раунд. Вкладка «Статистика → Фарм» всегда их показывает.',
    'Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), zählt die nächste Runde als Farming-Runde.':
        'Если в лобби виден глобус с красным крестом (кроссплей выключен), следующий раунд считается фарм-раундом.',
    'Custom Game – keine Wartezeit.':
        'Своя игра — без ожидания.',
    'Suche läuft: {time}':
        'Поиск: {time}',
    'Suche nach einem Match gestartet.':
        'Начат поиск матча.',
    'Lobby verlassen – sie zählt für keine Runde.':
        'Лобби покинуто — оно не относится ни к одному раунду.',
    'Suche abgebrochen.':
        'Поиск отменён.',
    'Lobby gefunden nach {time}{role}.':
        'Лобби найдено через {time}{role}.',
    'Lobby gefunden{role}.':
        'Лобби найдено{role}.',
    'Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit.':
        'Лобби было видно лишь мельком — роль и кроссплей взяты оттуда, без времени ожидания.',
    'Wartezeit {time}':
        'ожидание {time}',
    '{n}× Aussetzer':
        'обрывов: {n}×',
    'Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).':
        'Список выживших в матче: сыграно за {role} (не так, как прочитано в лобби).',
    'Ergebnisbildschirm (zweiter Blick): gespielt als {role}.':
        'Экран результатов (вторая проверка): сыграно за {role}.',
    'Ergebnisbildschirm: gespielt als {role}.':
        'Экран результатов: сыграно за {role}.',
    'Wartezeit':
        'Время ожидания',
    'Regionen':
        'Регионы',
    'Markierte Runde:':
        'Выбранный раунд:',
    'Benachrichtigungen':
        'Уведомления',
    'Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.':
        'Раунд на карте {map} не засчитан: его конец не распознан.',
    'Runde gespeichert, die vorher nicht geschrieben werden konnte.':
        'Сохранён раунд, который раньше не удалось записать.',
    'Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder ein grösseres Ziel wählen.':
        'Слишком длинно для {mb} МБ: помещается не более {limit} с, этот клип длится {seconds} с – укоротите его или выберите больший размер.',
    'Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer schneiden oder ein grösseres Ziel wählen.':
        'Даже со второй попытки файл получился больше {mb} МБ и не был сохранён – укоротите клип или выберите больший размер.',
    '⚠ zu lang für {mb} MB (höchstens {limit} s)':
        '⚠ слишком длинно для {mb} МБ (не более {limit} с)',
    'Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt vorher nach {folder}. Das Programm startet danach neu.':
        'Заменить все настройки настройками из файла – включая ваши заметки по картам и убийцам, избранное и шаблоны монтажа? Сначала копия текущих настроек сохраняется в {folder}. После этого программа перезапустится.',
    'Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).':
        'Не удалось сохранить копию настроек – ничего не импортировано ({error}).',
    'Einstellungen vor dem Import gesichert: {name}':
        'Настройки сохранены перед импортом: {name}',
    'settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre Fog Scout neu starten.':
        'settings.json заблокирован другой программой – этот сеанс работает со значениями по умолчанию и ничего не сохраняет, файл остаётся без изменений. Перезапустите Fog Scout, когда блокировка снимется.',
    'Einstellungen gesperrt':
        'Настройки заблокированы',
    'Ein Projektstand von {when} wurde beim Speichern unterbrochen und nicht geöffnet. Der Stand davor liegt in den Sicherungen.':
        'Сохранение состояния проекта от {when} было прервано, оно не открыто. Предыдущее состояние лежит в резервных копиях.',
    'Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt.':
        'Там уже появился файл проекта – ничего не восстановлено.',
    'Einstellungen exportieren …':
        'Экспорт настроек…',
    'Einstellungen importieren …':
        'Импорт настроек…',
    'Einstellungen exportieren':
        'Экспорт настроек',
    'Einstellungen importieren':
        'Импорт настроек',
    'Export fehlgeschlagen: {error}':
        'Ошибка экспорта: {error}',
    'Einstellungen gesichert: {path}':
        'Настройки сохранены: {path}',
    'Das ist keine Einstellungsdatei von Fog Scout ({error}).':
        'Это не файл настроек Fog Scout ({error}).',
    'Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.':
        'Не удалось проверить шаблоны монтажа из файла – остаются прежние.',
    'Einstellungen importiert aus {path}.':
        'Настройки импортированы из {path}.',
    'Bitte das Programm jetzt neu starten.':
        'Перезапустите программу.',
    'Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, eigene Map-Zuordnungen, Overlay, Regionen … Die Statistik (rounds.jsonl) gehört nicht dazu.':
        'Сохраняет все настройки в файл: горячие клавиши, размер и поворот для каждой карты, свои назначения карт, оверлей, регионы… Статистика (rounds.jsonl) сюда не входит.',
    'Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende Werte (ältere Sicherung) bekommen ihren Standard.':
        'Загружает экспортированный файл настроек и перезапускает программу. Отсутствующие значения (старая копия) получают значения по умолчанию.',
    'Ton und Meldung, wenn eine Lobby gefunden wurde':
        'Звук и уведомление, когда лобби найдено',
    'Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist':
        'Напомнить, если отсчёт лобби истекает, а READY ещё не нажато',
    'Nur wenn DBD nicht das aktive Fenster ist':
        'Только если DBD не активное окно',
    'Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog Scout ein eigenes Fenster unten rechts – Windows blendet seine beim Spielen aus.':
        'Без Dead by Daylight уведомления показывает Windows. Пока игра запущена, Fog Scout показывает своё окно внизу справа — Windows во время игры скрывает свои.',
    'Meldung testen':
        'Тест уведомления',
    'Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.':
        'Показывает уведомление и проигрывает звук — так вы увидите, где оно появляется.',
    'Lobby gefunden':
        'Лобби найдено',
    'nach {time}':
        'через {time}',
    'READY drücken.':
        'Нажмите READY.',
    'Lobby startet gleich':
        'Лобби скоро начнётся',
    'Noch {n} s – READY ist noch nicht gedrückt.':
        'Осталось {n} с — READY ещё не нажато.',
    'Lobby-Countdown läuft ab, READY ist noch nicht gedrückt.':
        'Отсчёт лобби истекает, READY не нажато.',
    'Ø Ping':
        'Ср. пинг',
    'Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, wenn du während der Suche etwas anderes machst.':
        'Проигрывает звук и показывает уведомление Windows, как только DBD нашла лобби — удобно, если во время поиска вы заняты чем-то другим.',
    'Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.':
        'Напомнить ещё раз, когда отсчёт лобби опустится ниже 15 с, а вы не нажали READY.',
    'Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.':
        'Без уведомления, пока DBD на переднем плане — тогда вы и сами видите лобби.',
    'Bilanz der Sitzung zeigen, wenn DBD beendet wurde':
        'Показывать итоги сессии после закрытия DBD',
    'Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.':
        'Примерно через 15 с после закрытия DBD: уведомление с раундами сессии, временем игры и — при наличии данных матчей — средними убийствами, побегами и очками крови. Также в журнале.',
    'Sitzung beendet':
        'Сессия завершена',
    '1 Runde':
        '1 раунд',
    '{bp} BP':
        '{bp} BP',
    'Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)':
        'Сообщать, если раунд не принёс очков крови (лимит достигнут)',
    'Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe wie davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der Runde sind verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.':
        'Fog Scout считывает баланс очков крови в лобби вверху справа. Если после засчитанного раунда он такой же, как до него, лимит достигнут (обычно 5 миллионов, больше после наград из архивов) — очки за раунд потеряны. Звук и уведомление приходят и тогда, когда DBD на переднем плане; свои игры не учитываются.',
    'Blutpunkte unverändert: {bp} vor und nach der Runde – das Cap ist erreicht, die Punkte dieser Runde sind verfallen.':
        'Очки крови не изменились: {bp} до и после раунда — лимит достигнут, очки этого раунда потеряны.',
    'Blutpunkte-Cap erreicht':
        'Достигнут лимит очков крови',
    '{bp} BP vor und nach der Runde – im Blutnetz ausgeben, sonst bringt auch die nächste Runde nichts.':
        '{bp} BP до и после раунда — потратьте их в паутине крови, иначе и следующий раунд ничего не принесёт.',
    'Blutpunkte: +{gain} in dieser Runde, Stand {bp}.':
        'Очки крови: +{gain} за этот раунд, баланс {bp}.',
    'Blutpunkte: Stand {bp} nach der Runde, vorher {before}.':
        'Очки крови: баланс {bp} после раунда, до него {before}.',
    'BP-Stand':
        'Баланс BP',
    'Aussetzer':
        'Обрывы',
    'Alles sichern (ZIP) …':
        'Сохранить всё (ZIP)…',
    'Aus Sicherung wiederherstellen (ZIP) …':
        'Восстановить из копии (ZIP)…',
    'Aus Sicherung wiederherstellen':
        'Восстановить из копии',
    'Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. Die Einstellungen der Sicherung nur auf eigene Rückfrage.':
        'Объединяет копию из «Сохранить всё» с текущими данными: недостающие раунды, данные матчей, изображения карт и баннеры добавляются — то, что уже есть, остаётся как есть. Сначала показывает, что будет добавлено. Настройки из копии — только по отдельному вопросу.',
    'Während einer Runde nicht möglich – nach dem Rundenende noch einmal.':
        'Во время раунда невозможно — повторите после его окончания.',
    'Das ist keine Sicherung von Fog Scout ({error}).':
        'Это не резервная копия Fog Scout ({error}).',
    '{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner':
        'Раунды: {rounds}, не засчитанные раунды: {lost}, матчи: {matches}, изображения/баннеры: {files}',
    'fehlende Angaben zu {n} Matches':
        'недостающие данные матчей: {n}',
    'Alles aus der Sicherung ist schon da – nichts hinzuzufügen.':
        'Всё из копии уже есть — добавлять нечего.',
    'Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher kommt eine Kopie der Runden und Match-Daten nach backup/.':
        'Добавить из копии: {what}. Уже есть (останется как есть): {known}. Сначала копия раундов и данных матчей сохраняется в backup/.',
    'Zusammenführen':
        'Объединить',
    'Wiederherstellen fehlgeschlagen: {error}':
        'Ошибка восстановления: {error}',
    'Aus der Sicherung hinzugefügt: {what}.':
        'Добавлено из копии: {what}.',
    'Einstellungen der Sicherung nicht lesbar: {error}':
        'Не удаётся прочитать настройки из копии: {error}',
    'Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen.':
        'Копия содержит и настройки — их применение заменит текущие.',
    'Installation prüfen':
        'Проверить установку',
    'Prüft, ob alle Teile des Programms da sind und laufen.':
        'Проверяет, что все части программы на месте и работают.',
    'Alles in Ordnung – {n} Prüfungen bestanden.':
        'Всё в порядке — проверок пройдено: {n}.',
    'Fehler gefunden – Einzelheiten im Log.':
        'Найдены ошибки — подробности в журнале.',
    'Keine weiteren Einzelheiten.':
        'Других подробностей нет.',
    '{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.':
        '{n}× страница статистики не указывает результат — это не учитывается.',
    'Installation wird geprüft …':
        'Проверка установки…',
    'Installation prüfen – Fehler: {line}':
        'Проверка установки — сбой: {line}',
    '{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup erneut ausführen) behebt fehlende Dateien meist.':
        'Не пройдено проверок: {n} из {total} — подробности в журнале. Переустановка (повторный запуск установщика) обычно восстанавливает недостающие файлы.',
    'Alle {n} Prüfungen bestanden: {names}.':
        'Все проверки ({n}) пройдены: {names}.',
    'Installation prüfen: {text}':
        'Проверка установки: {text}',
    'Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, Telemetrie aus, Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft als eigener Prozess, Ergebnis im Log.':
        'Проверяет, что всё на месте и работает: файлы программы, изображения карт, библиотеки, каждый модуль, отключённая телеметрия, распознавание текста, ffmpeg, Qt — та же самопроверка, что и при каждой сборке. Выполняется отдельным процессом, результат в журнале.',
    'Alles sichern':
        'Сохранить всё',
    'Gesichert: {n} Dateien in {path}':
        'Сохранено: файлов — {n}, в {path}',
    'Sichern fehlgeschlagen: {error}':
        'Ошибка сохранения: {error}',
    'Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), eigene Kartenbilder und den Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für einen anderen PC. Aufnahmen und Logs bleiben draussen.':
        'Упаковывает раунды, данные матчей, настройки (без паролей и значений, привязанных к этому ПК), свои изображения карт и корпус баннеров в один ZIP-файл — для хранения или для другого ПК. Записи и журналы не входят.',
    'Spielmodus':
        'Режим игры',
    'Eigener Charakter':
        'Свой персонаж',
    'Herkunft':
        'Источник',
    'nur Match-Daten':
        'только данные матча',
    'Eigene Perks':
        'Свои навыки',
    'JSON (für eigene Auswertungen)':
        'JSON (для своего анализа)',
    'Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für eigene Auswertungen (Python, Tabellen, jq).':
        'Список с одним объектом на раунд, заголовки столбцов — ключи; для своего анализа (Python, таблицы, jq).',
    'Rolle für {map} ({when}) auf {role} geändert.':
        'Роль для {map} ({when}) изменена на {role}.',
    'Rolle konnte nicht gespeichert werden: {error}':
        'Не удалось сохранить роль: {error}',
    'Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).':
        'Считать этот раунд раундом за убийцу (если распознавание ошиблось).',
    'Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).':
        'Считать этот раунд раундом за выжившего (если распознавание ошиблось).',
    'Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.':
        'Считать этот раунд своей игрой — тогда он не учитывается во времени ожидания.',
    'Noch keine Wartezeiten in dieser Auswahl.':
        'В этой выборке пока нет времени ожидания.',
    'nach Wochentag':
        'по дням недели',
    'nach Uhrzeit':
        'по времени суток',
    'nach Region':
        'по регионам',
    'Wann/Wo':
        'Когда/где',
    'Ø Wartezeit':
        'Ср. ожидание',
    'Kürzeste':
        'Кратчайшее',
    'Warten':
        'Ожидание',
    'Uhr':
        'ч',
    'Montag':
        'Понедельник',
    'Dienstag':
        'Вторник',
    'Mittwoch':
        'Среда',
    'Donnerstag':
        'Четверг',
    'Freitag':
        'Пятница',
    'Samstag':
        'Суббота',
    'Sonntag':
        'Воскресенье',
    'Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm die Suche gesehen hat. Custom Games haben keine Wartezeit.':
        'Измеряется от «CANCEL» (идёт поиск) до найденного лобби — только если программа видела поиск. У своих игр нет времени ожидания.',
    'Map-Namen oben einfügen (wie bei den mitgelieferten Karten)':
        'Добавить название карты сверху (как у встроенных карт)',
    'Das Bild hat oben schon einen Namen – es wird keiner hinzugefügt.':
        'На изображении уже есть название сверху — новое не добавляется.',
    'Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.':
        'Пишет название карты белым с тенью над картой, в стиле встроенных карт. Если название сверху уже есть, ничего не происходит. При повороте карты название остаётся горизонтальным.',
    'Drehen':
        'Повернуть',
    'Karte drehen':
        'Повернуть карту',
    'Etage wechseln':
        'Сменить этаж',
    'Beide Etagen':
        'Оба этажа',
    'Etage {n} von {total}':
        'Этаж {n} из {total}',
    'Diese Map hat nur eine Etage.':
        'У этой карты только один этаж.',
    'Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → unten → oben → beide. Gilt bis zur nächsten Map.':
        'Переключает, что показывают карты с этажами (Midwich): оба друг под другом → нижний → верхний → оба. Действует до следующей карты.',
    'Etagen untereinander zeigen':
        'Показывать этажи друг под другом',
    'An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ oder der Hotkey schaltet jederzeit um.':
        'Вкл.: карты с этажами (Midwich) показывают все этажи друг под другом, верхний над нижним — каждый размером с обычную карту, насколько хватает места. Выкл.: начинают с нижнего этажа. Кнопка «Этаж» или горячая клавиша переключают в любой момент.',
    '{map} um {deg}° gedreht.':
        '{map} повёрнута на {deg}°.',
    'Drehung für {map} entfernt.':
        'Поворот для {map} удалён.',
    'Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name darüber bleibt aufrecht, die Zahlen in der Karte drehen sich mit.':
        'Поворачивает показанную карту на 90° по часовой стрелке (запоминается для каждой карты). Название карты над ней остаётся горизонтальным, цифры внутри карты поворачиваются вместе с ней.',
    'Eigene Grösse für {map} entfernt – es gilt wieder der Schieberegler.':
        'Свой размер для {map} удалён — снова действует ползунок.',
    'Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder der Schieberegler für alle Maps.':
        'Удаляет свой размер и поворот показанной карты — снова действует ползунок для всех карт.',
    'Deckkraft':
        'Непрозрачность',
    'Nur zeigen, wenn DBD das aktive Fenster ist':
        'Показывать только когда DBD — активное окно',
    'Map-Namen über der Karte anzeigen':
        'Название карты над картой',
    'Rundentimer unter der Karte anzeigen':
        'Таймер раунда под картой',
    'Transparenter Rand um die Karte':
        'Прозрачный край вокруг карты',
    'Map beim Match-Start automatisch erkennen':
        'Распознавать карту автоматически при начале матча',
    'Overlay ausblenden, sobald ich nicht mehr in der Runde bin':
        'Скрывать оверлей, как только я вышел из раунда',
    'erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD':
        'распознаёт экран результатов, лобби/меню, экран загрузки и закрытие DBD',
    'Overlay pausieren, solange ein DBD-Menü offen ist':
        'Ставить оверлей на паузу, пока открыто меню DBD',
    'erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)':
        'распознаётся по видимому указателю мыши (меню ESC, экран результатов, лобби)',
    'Spielsprache (Map-Namen)':
        'Язык игры (названия карт)',
    'Erweitert':
        'Дополнительно',
    'Erweitert (Fehlersuche)':
        'Дополнительно (поиск неполадок)',
    'Technik':
        'Технические',
    'Punkte der Score Events oben rechts zählen': 'Считать очки событий счёта справа вверху',
    'im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde': 'в матче до 4 взглядов в секунду на угол; очки по категориям сохраняются с раундом',
    'Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.': 'В матче читает события счёта справа вверху (название, очки, категорию по значку, заполнение кольца) и считает каждое один раз – очки по категориям потом сохраняются с раундом.',
    'Punkte dieser Runde (gezählt, oben rechts): {points}': 'Очки этого раунда (подсчитано справа вверху): {points}',
    'Auch erkennen, wenn andere Fenster über DBD liegen':
        'Распознавать и тогда, когда DBD закрыта другими окнами',
    'Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist':
        'захват окна как в OBS, только пока DBD в фоне',
    'Scans/Sek.':
        'Сканов/с',
    'Rundenende-Erkennung: {state}':
        'Распознавание конца раунда: {state}',
    'Debug-Bilder speichern':
        'Сохранять отладочные изображения',
    'Banner jeder Erkennung für „Erkennung prüfen“ sammeln':
        'Сохранять баннер каждого распознавания для «Проверить распознавание»',
    '{n} Banner gesammelt':
        'Сохранено баннеров: {n}',
    '1 Banner gesammelt':
        'Сохранён 1 баннер',
    'letzte Prüfung: {hits} von {total} erkannt':
        'последняя проверка: распознано {hits} из {total}',
    'Erkennung prüfen':
        'Проверить распознавание',
    'Korpus exportieren …':
        'Экспорт корпуса…',
    'Korpus exportieren':
        'Экспорт корпуса',
    'Korpus-Ordner öffnen':
        'Открыть папку корпуса',
    'Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map.':
        'Баннеров пока нет — они появляются с каждой распознанной картой.',
    'Erkennung prüfen: {n} Banner werden neu gelesen …':
        'Проверка распознавания: повторное чтение баннеров ({n})…',
    'Erkennung prüfen fehlgeschlagen: {error}':
        'Ошибка проверки распознавания: {error}',
    '{hits} von {total} Bannern wieder erkannt ({seconds} s).':
        'Снова распознано баннеров: {hits} из {total} ({seconds} с).',
    '{n} nicht lesbar.':
        'Нечитаемых: {n}.',
    'Erkennung prüfen: {text}':
        'Проверка распознавания: {text}',
    'Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}':
        'Проверка распознавания — {stamp}: ожидалось {want}, прочитано «{read}» → {got}',
    'Die Treffer, die fehlen, stehen im Log.':
        'Нераспознанные баннеры указаны в журнале.',
    'Korpus exportiert: {n} Dateien nach {path}':
        'Корпус экспортирован: файлов — {n}, в {path}',
    'Korpus exportieren fehlgeschlagen: {error}':
        'Ошибка экспорта корпуса: {error}',
    'Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen zeigen; er bleibt auf diesem PC.':
        'Сохраняет для каждой распознанной карты фрагмент вокруг линии баннера (название и мир) в папке данных в corpus/, не более 300 — основа для «Проверить распознавание». Фрагмент может показывать левый край HUD с именами игроков; он остаётся на этом ПК.',
    'Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.':
        'Заново читает все сохранённые баннеры и считает, сколько из них снова дают сохранённую карту — после обновления или смены языка игры. Работает в фоне, результат в журнале.',
    'Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.':
        'Упаковывает все сохранённые баннеры со сведениями в ZIP-файл — например, чтобы передать их в тесты проекта. Сначала просмотрите изображения: на них могут быть имена игроков.',
    'Öffnet den Ordner corpus/ im Datenordner.':
        'Открывает папку corpus/ в папке данных.',
    'Bildschirm jetzt scannen':
        'Сканировать экран сейчас',
    'Diagnose kopieren':
        'Копировать диагностику',
    'Serverregionen':
        'Регионы серверов',
    'Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie anwendest und DBD neu startest.':
        'Галочка: здесь DBD ищет сейчас. Замок: заблокировано. В рамке: ваш выбор. Он действует, как только вы его примените и перезапустите DBD.',
    'Region':
        'Регион',
    'Ping messen':
        'Измерить пинг',
    'Auswahl anwenden':
        'Применить выбор',
    'Alles freigeben':
        'Разрешить все',
    'Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder erlaubt noch verboten – du entscheidest selbst.':
        'С VPN всё равно можно попасть в другое место. BHVR не разрешала и не запрещала такие программы — решать вам.',
    'Warte auf Windows (Administratorrechte) …':
        'Ожидание Windows (права администратора)…',
    'Aus':
        'Выкл.',
    'DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.':
        'DBD работает в {w}×{h}, меньше 1920×1080: кнопка лобби и имя убийцы читаются менее надёжно, карта — почти как обычно. Если можно, увеличьте окно.',
    'DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.':
        'Окно DBD уже, чем 16:9 ({w}×{h}): такая форма не проверялась, распознавание карты и конца раунда может ошибаться. Надёжнее всего: 16:9 или шире.',
    'hosts-Datei nicht lesbar: {error}':
        'Файл hosts не читается: {error}',
    'DBD sucht zurzeit nur hier: {regions}.':
        'Сейчас DBD ищет только здесь: {regions}.',
    'DBD sucht zurzeit überall ausser hier: {regions}.':
        'Сейчас DBD ищет везде, кроме: {regions}.',
    '(keine)':
        '(нет)',
    'Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.':
        'Своего выбора нет, но другие записи блокируют регионы.',
    'Keine Region gesperrt – DBD wählt selbst.':
        'Ни один регион не заблокирован — DBD выбирает сама.',
    'anderen Programmen':
        'других программ',
    ' Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).':
        ' Есть записи ({n}) от {who} для серверов DBD (при применении будут заменены).',
    'Serverregionen: {text}':
        'Регионы серверов: {text}',
    'Messe Ping zu den Serverregionen …':
        'Измерение пинга до регионов серверов…',
    'Ping fehlgeschlagen: {error}':
        'Ошибка пинга: {error}',
    'Keine Region hat geantwortet (Internet/Firewall/VPN?).':
        'Ни один регион не ответил (интернет/брандмауэр/VPN?).',
    'Bitte mindestens eine Region auswählen.':
        'Выберите хотя бы один регион.',
    '{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server werden dabei entfernt.':
        'Существующие записи других программ (например, Make Your Choice) для серверов DBD будут удалены: {n}.',
    'Danach DBD neu starten, damit es wirkt.':
        'Затем перезапустите DBD, чтобы изменения вступили в силу.',
    'Serverregionen anwenden':
        'Применить регионы серверов',
    'Nur noch {names} erlaubt':
        'Разрешены только {names}',
    'Es ist nichts gesperrt.':
        'Ничего не заблокировано.',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?':
        'Удалить из файла hosts все блокировки регионов серверов DBD (включая блокировки Make Your Choice)?',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?':
        'Удалить из файла hosts все блокировки регионов серверов DBD?',
    'Serverregionen freigeben':
        'Разрешить регионы серверов',
    'Alle Regionen freigegeben':
        'Все регионы разрешены',
    'Serverregionen: {text}. DBD neu starten, damit es wirkt.':
        'Регионы серверов: {text}. Перезапустите DBD, чтобы изменения вступили в силу.',
    'Übernommen. DBD jetzt neu starten.':
        'Применено. Перезапустите DBD сейчас.',
    'Keine Änderung nötig.':
        'Изменений не требуется.',
    'unbekannter Fehler':
        'неизвестная ошибка',
    'Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren Regionen unabhängig von der hosts-Datei. In Make Your Choice „Revert to Default“ drücken.':
        'Найдены правила брандмауэра Make Your Choice («Enforced») — они блокируют регионы независимо от файла hosts. Нажмите «Revert to Default» в Make Your Choice.',
    'Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).':
        'Внимание: активны правила брандмауэра Make Your Choice (см. журнал).',
    'Europa':
        'Европа',
    'Amerika':
        'Америка',
    'Asien':
        'Азия',
    'Ozeanien':
        'Океания',
    'frei':
        'разрешён',
    'gesperrt':
        'заблокирован',
    'gesperrt (fremd)':
        'заблокирован (другая программа)',
    'umgeleitet (fremd)':
        'перенаправлен (другая программа)',
    'Frankfurt':
        'Франкфурт',
    'Irland':
        'Ирландия',
    'London':
        'Лондон',
    'USA Ost (N. Virginia)':
        'США Восток (Сев. Вирджиния)',
    'USA Ost (Ohio)':
        'США Восток (Огайо)',
    'USA West (N. Kalifornien)':
        'США Запад (Сев. Калифорния)',
    'USA West (Oregon)':
        'США Запад (Орегон)',
    'Kanada (Zentral)':
        'Канада (Центр)',
    'Südamerika (São Paulo)':
        'Южная Америка (Сан-Паулу)',
    'Tokio':
        'Токио',
    'Seoul':
        'Сеул',
    'Mumbai':
        'Мумбаи',
    'Singapur':
        'Сингапур',
    'Hongkong':
        'Гонконг',
    'Sydney':
        'Сидней',
    'Name nicht auflösbar':
        'имя не удаётся разрешить',
    'Start mit Administratorrechten fehlgeschlagen (Fehler {code}).':
        'Не удалось запустить с правами администратора (ошибка {code}).',
    'Abgebrochen (keine Administratorrechte erteilt).':
        'Отменено (права администратора не предоставлены).',
    'Fehler: {error}':
        'Ошибка: {error}',
    'Statistik':
        'Статистика',
    'Log':
        'Журнал',
    'Maps':
        'Карты',
    'Map':
        'Карта',
    'Runden':
        'Раунды',
    'Ø Dauer':
        'Ср. длительность',
    'Letzte Runden':
        'Последние раунды',
    'Gesamter Zeitraum':
        'За всё время',
    'Heute':
        'Сегодня',
    'Diese Woche':
        'Эта неделя',
    'Dieser Monat':
        'Этот месяц',
    'Dieses Jahr':
        'Этот год',
    'Alle Regionen':
        'Все регионы',
    'Alle Killer':
        'Все убийцы',
    'Häufigste Map':
        'Самая частая карта',
    'Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen bisherigen Runden.':
        'Выбранное имя (облик или новый убийца) отныне считается выбранным убийцей — и во всех прошлых раундах.',
    'Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen wurden.':
        'Удаляет все свои назначения убийц; имена снова показываются так, как были прочитаны.',
    'Zuordnen':
        'Назначить',
    'Warte auf Map':
        'Ожидание карты',
    'Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf Map“, darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, wenn du die Karte selbst ausgeblendet hast.':
        'Пока DBD работает и карта не показана, оверлей показывает маленькую карточку: «Ожидание карты», под ней поиск/лобби (например, «Поиск: 02:13 · Nurse») или последний раунд. Не тогда, когда вы сами скрыли карту.',
    'Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen':
        'Без карты: показывать «Ожидание карты» и состояние лобби',
    'Killer der Runde:':
        'Убийца раунда:',
    'Killer setzen':
        'Задать убийцу',
    'Notiz zum Killer:':
        'Заметка об убийце:',
    'Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden':
        'Быстрее всего в это время суток ({span} ч): {region} — ожидание {wait} (медиана), раунды: {n}',
    'Ø {ping} ms':
        'Ср. {ping} мс',
    'danach {region} ({wait})':
        'затем {region} ({wait})',
    'Notiz speichern':
        'Сохранить заметку',
    'Notiz zu {killer} gespeichert.':
        'Заметка о {killer} сохранена.',
    'Notiz zu {killer} gelöscht.':
        'Заметка о {killer} удалена.',
    'Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der Map-Notiz, sobald dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der Lobby). Leer speichern löscht sie.':
        'Своя заметка о выбранном убийце, например «Ловкий, не перепрыгивать». Показывается в игре под заметкой карты, как только этот убийца в раунде (ваш убийца или, если вы выживший, тот, что из лобби). Сохранение пустой заметки удаляет её.',
    'Killer konnte nicht gespeichert werden: {error}':
        'Не удалось сохранить убийцу: {error}',
    'Killer für {map} ({when}) auf {killer} gesetzt.':
        'Убийца для {map} ({when}) задан: {killer}.',
    'Map der Runde:':
        'Карта раунда:',
    'Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, eigener Rekord und die Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.':
        'Задаёт карту только для выбранных раундов — если баннер прочитан неверно. Статистика, свои итоги и связь с данными матчей следуют за ней; запись сохраняет своё имя.',
    'Map setzen':
        'Задать карту',
    'Map konnte nicht gespeichert werden: {error}':
        'Не удалось сохранить карту: {error}',
    'Map der Runde vom {when} auf {map} gesetzt.':
        'Карта раунда от {when} задана: {map}.',
    'Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie fälschlich als Survivor gezählt wurde oder der Name falsch gelesen wurde.':
        'Задаёт убийцу только для выбранного раунда и считает его раундом за убийцу — например, если он ошибочно засчитан как раунд за выжившего или имя прочитано неверно.',
    'Zuordnungen löschen':
        'Удалить назначения',
    '„{name}“ zählt jetzt als {killer}.':
        '«{name}» теперь считается как {killer}.',
    'Alle eigenen Killer-Zuordnungen löschen?':
        'Удалить все свои назначения убийц?',
    'Killer-Zuordnungen gelöscht.':
        'Назначения убийц удалены.',
    'ohne Region':
        'нет региона',
    'Anteil':
        'Доля',
    'Wann':
        'Когда',
    'Dauer':
        'Длительность',
    'Alle Runden löschen …':
        'Удалить все раунды…',
    'Runde löschen':
        'Удалить раунд',
    'Ø {kills} Kills · {n} Runden':
        'Ср. {kills} убийств · раунды: {n}',
    'Killer: Ø {kills} Kills, {four}× 4K ({n})':
        'Убийца: ср. {kills} убийств, 4K: {four}× ({n})',
    'Survivor: {share} entkommen ({n})':
        'Выживший: сбежал в {share} ({n})',
    '{share} entkommen · {n} Runden':
        'побеги: {share} · раунды: {n}',
    'Eigene Bilanz unter dem Timer':
        'Свои итоги под таймером',
    'Eigene Notiz unter dem Timer':
        'Своя заметка под таймером',
    'Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.':
        'Показывает вашу заметку о карте под таймером раунда — пишется на странице «Карты» (щёлкните карту или правой кнопкой → «Изменить заметку…»), не более четырёх строк.',
    'Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer gezeigt (höchstens vier Zeilen). Leer = keine Notiz.':
        'Ваша заметка об этой карте — сохраняется по мере ввода и показывается в игре под таймером (не более четырёх строк). Пусто = без заметки.',
    'Eigene Notiz (im Spiel unter dem Timer)':
        'Своя заметка (в игре под таймером)',
    'z. B. Shack links vom Main, Gen im Keller …':
        'например, хижина слева от главного здания, генератор в подвале…',
    'Notiz bearbeiten …':
        'Изменить заметку…',
    'Map-Stile':
        'Стили карт',
    'Alle auf einmal':
        'Все сразу',
    'Kartenstile für {map} werden im Hintergrund erstellt.':
        'Стили карты {map} создаются в фоне.',
    'Kartenstil {style} für {map} wird im Hintergrund erstellt.':
        'Стиль {style} карты {map} создаётся в фоне.',
    'Eigene Notiz':
        'Своя заметка',
    'Eigene Notiz: {note}':
        'Своя заметка: {note}',
    'Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.':
        'Показывает под таймером раунда ваши успехи на этой карте: средние убийства за убийцу, долю побегов за выжившего — по раундам с данными страницы статистики, начиная с 3 раундов.',
    'Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch erkannt wurde. Fragt vorher nach.':
        'Удаляет выбранный раунд из статистики — например, если карта прочитана неверно посреди матча. Сначала спрашивает.',
    'Runde {what} aus der Statistik löschen?':
        'Удалить раунд {what} из статистики?',
    'Runde konnte nicht gelöscht werden: {error}':
        'Не удалось удалить раунд: {error}',
    'Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte noch einmal auswählen.':
        'Ничего не удалено: эти раунды тем временем изменились. Выберите их ещё раз.',
    'Runde gelöscht: {map} ({when}).':
        'Раунд удалён: {map} ({when}).',
    'Noch keine Runden gespeichert.':
        'Сохранённых раундов пока нет.',
    'Alle Runden löschen':
        'Удалить все раунды',
    'Alle gespeicherten Runden löschen? Vorher wird eine Kopie in {folder}/ angelegt.':
        'Удалить все сохранённые раунды? Сначала копия сохраняется в {folder}/.',
    'Es sind keine Runden gespeichert.':
        'Сохранённых раундов нет.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden – die Runden bleiben gespeichert.':
        'Не удалось создать копию в {folder}/ — раунды остаются сохранёнными.',
    '1 Änderung wartet noch: anwenden und DBD neu starten.':
        '1 изменение ожидает: примени его и перезапусти DBD.',
    '{n} Änderungen warten noch: anwenden und DBD neu starten.':
        'Ожидающих изменений: {n}. Примени их и перезапусти DBD.',
    'Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine Montage (mehrere markieren: Strg- oder Umschalt-Klick).':
        'Открывает выбранные раунды или клипы друг за другом в большом редакторе — как один монтаж (выбрать несколько: Ctrl или Shift + щелчок).',
    'Ursache: {cause}':
        'Причина: {cause}',
    'Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.':
        'Ни один регион не выбран — выберите хотя бы один для «Применить выбор».',
    'Anwenden':
        'Применить',
    'Freigeben':
        'Разблокировать',
    'Importieren':
        'Импорт',
    'Markieren':
        'Отметить',
    "Runde läuft noch":
        "Раунд ещё идёт",
    "Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und bleibt erhalten.":
        "Если сейчас выйти из Fog Scout, этот раунд не будет учтён до конца. Идущая запись закончится здесь и сохранится.",
    "Weiterlaufen lassen":
        "Оставить запущенным",
    'Trotzdem beenden':
        'Всё равно выйти',
    'Rundenverlauf gelöscht.':
        'История раундов удалена.',
    'Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, vorher kommt eine Kopie in den Ordner backup.':
        'Удаляет все сохранённые раунды (файл rounds.jsonl) — после вопроса; сначала копия сохраняется в папку резервных копий.',
    'Leeren':
        'Очистить',
    'Log-Datei öffnen':
        'Открыть файл журнала',
    'Sprache und Darstellung':
        'Язык и внешний вид',
    'Wirkt nach dem nächsten Start des Programms.':
        'Вступит в силу при следующем запуске программы.',
    'Sprache geändert – wirkt nach dem nächsten Start des Programms.':
        'Язык изменён — вступит в силу при следующем запуске программы.',
    'Dark Mode':
        'Тёмный режим',
    'Hotkeys':
        'Горячие клавиши',
    'Standard':
        'По умолчанию',
    'Zum Ändern anklicken und die neue Tastenkombination drücken.':
        'Щёлкните, чтобы изменить, затем нажмите новое сочетание клавиш.',
    'Start und Infobereich':
        'Запуск и область уведомлений',
    'Beim Minimieren in den Infobereich':
        'Сворачивать в область уведомлений',
    'Mit Windows starten':
        'Запускать вместе с Windows',
    'Updates':
        'Обновления',
    'Beim Start Updates installieren':
        'Устанавливать обновления при запуске',
    'nur über start.bat bzw. die Desktop-Verknüpfung; eigene Änderungen werden nie überschrieben':
        'только через start.bat или ярлык на рабочем столе; ваши изменения никогда не перезаписываются',
    'Eigene Map-Zuordnungen':
        'Свои назначения карт',
    'Jetzt nach Updates suchen':
        'Проверить обновления',
    'Aktualisieren und neu starten':
        'Обновить и перезапустить',
    'Suche nach Updates …':
        'Проверка обновлений…',
    "Bei neuem Update":
        "Когда есть обновление",
    "Pop-up zeigen":
        "Показать окно",
    "Automatisch installieren":
        "Устанавливать автоматически",
    "Nicht suchen":
        "Не проверять",
    "Update verfügbar":
        "Доступно обновление",
    "Fog Scout {version} ist da – zum Installieren das Fenster öffnen.":
        "Вышел Fog Scout {version} – откройте окно, чтобы установить.",
    "Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst sich danach und startet neu.":
        "Вышел Fog Scout {version} (сборка {build}). Загрузить и установить сейчас? После этого программа закроется и запустится снова.",
    "Die automatische Installation dieses Updates ist nicht durchgelaufen.":
        "Автоматическая установка этого обновления не завершилась.",
    "Update auf Fog Scout {version}":
        "Обновление до Fog Scout {version}",
    "Download":
        "Загрузка",
    "Prüfung":
        "Проверка",
    "Installation":
        "Установка",
    "Wird heruntergeladen":
        "Идёт загрузка",
    "Bereit zum Installieren":
        "Готово к установке",
    "Wird installiert":
        "Идёт установка",
    "Warten auf deine Zustimmung":
        "Ожидается ваше разрешение",
    "Update unterbrochen":
        "Обновление прервано",
    "Erneut versuchen":
        "Повторить",
    "Minimieren":
        "Свернуть",
    "{got} von {total} MB":
        "{got} из {total} МБ",
    "noch etwa {n} s":
        "осталось примерно {n} с",
    "noch etwa {n} min":
        "осталось примерно {n} мин",
    "Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter.":
        "Windows спросит, можно ли программе установки внести изменения. Нажмите «Да», чтобы продолжить.",
    "Windows fragt nach Administratorrechten …": "Windows запрашивает права администратора …",
    "Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet Fog Scout neu.":
        "Fog Scout сейчас закроется. Затем программа установки покажет ход и снова запустит Fog Scout.",
    "Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind.":
        "Установка начнётся, как только будут закрыты DBD, записи и редакторы.",
    "Später":
        "Позже",
    'Update-Prüfung fehlgeschlagen: {error}':
        'Ошибка проверки обновлений: {error}',
    'Kein Update – Version {version} (Build {build}) ist aktuell.':
        'Обновлений нет — версия {version} (сборка {build}) актуальна.',
    'Update verfügbar: {old} → {new} (Build {build}).':
        'Доступно обновление: {old} → {new} (сборка {build}).',
    'Lade Update …':
        'Загрузка обновления…',
    'GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.':
        'GitHub сейчас не отвечает (HTTP {code}) — повторите через несколько минут.',
    'Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.':
        'Нет ответа от GitHub (тайм-аут/соединение) — повторите позже.',
    'GitHub antwortet nicht – neuer Versuch {n} von {total} …':
        'GitHub не отвечает — попытка {n} из {total}…',
    'Lade Update … {pct} %':
        'Загрузка обновления… {pct} %',
    'Update nicht geladen: {error}':
        'Обновление не загружено: {error}',
    'Update {version} (Build {build}) geladen und geprüft.':
        'Обновление {version} (сборка {build}) загружено и проверено.',
    'Update installieren':
        'Установить обновление',
    'Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt installieren? Das Programm schliesst sich und startet danach neu.':
        'Fog Scout {version} (сборка {build}) загружен и проверен по SHA-256. Установить сейчас? Программа закроется и затем запустится снова.',
    'Installieren':
        'Установить',
    'Programm schliesst sich und installiert das Update …':
        'Программа закрывается и устанавливает обновление…',
    'Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder fehlt. Bitte das Update noch einmal laden.':
        'Обновление не запущено: файл установщика изменился после загрузки или отсутствует. Загрузите обновление ещё раз.',
    'Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen ({error}). Bitte das Update noch einmal laden.':
        'Обновление не запущено: файл установщика не удалось безопасно разместить ({error}). Загрузите обновление снова.',
    'Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). Erneut versuchen oder das Setup selbst starten:\n{path}':
        'Не удалось запустить установщик (запрос администратора отменён?). Повторите или запустите установщик сами:\n{path}',
    'Neustart nicht möglich: {error}':
        'Перезапуск невозможен: {error}',
    'Nur unter Windows: bitte das Programm über start.bat neu starten.':
        'Только Windows: перезапустите программу через start.bat.',
    'Programm startet neu und installiert das Update …':
        'Программа перезапускается и устанавливает обновление…',
    'Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert wird erst mit „Aktualisieren und neu starten“.':
        'Спрашивает GitHub, есть ли новая версия (только по этому щелчку). Устанавливается она только кнопкой «Обновить и перезапустить».',
    'Beendet das Programm und startet es über start.bat neu – dabei wird das Update installiert. Die installierte Version lädt das Setup, prüft es per SHA-256 und fragt vor dem Installieren.':
        'Закрывает программу и снова запускает её через start.bat — который устанавливает обновление. Установленная версия загружает установщик, проверяет его по SHA-256 и спрашивает перед установкой.',
    'Alle löschen':
        'Удалить все',
    'Datenordner öffnen':
        'Открыть папку данных',
    'Karten-Ordner öffnen':
        'Открыть папку карт',
    'liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.':
        'от игры читает только пиксели экрана и сведения об окнах, не отправляет в игру никакого ввода.',
    'Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene Gefahr (siehe LICENSE).':
        'Неофициальный фанатский инструмент, не одобрен Behaviour Interactive — используйте на свой риск (см. LICENSE).',
    'Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca Fontanot (DBD Map Overlay).':
        'Изображения карт: Lethia и diesermerlin (hens333.com/callouts, с разрешения Hens) · названия карт: Luca Fontanot (DBD Map Overlay).',
    'Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen.':
        'Нет. Неизвестные названия карт можно назначить в главном окне после матча.',
    'Eigene Zuordnungen':
        'Свои назначения',
    'Alle eigenen Map-Zuordnungen löschen?':
        'Удалить все свои назначения карт?',
    'Eigene Map-Zuordnungen gelöscht.':
        'Свои назначения карт удалены.',
    'Spielsprachen: {langs}':
        'Языки игры: {langs}',
    'Wird eingerichtet …':
        'Настройка…',
    'Startet ab jetzt mit Windows im Infobereich.':
        'Отныне запускается вместе с Windows в области уведомлений.',
    'Startet nicht mehr mit Windows.':
        'Больше не запускается вместе с Windows.',
    'Startet ab jetzt mit Windows im Infobereich (abschaltbar unter Einstellungen → Allgemein).':
        'Отныне запускается вместе с Windows в области уведомлений (отключается в «Настройки → Общие»).',
    'Autostart mit Windows fehlgeschlagen: {error}':
        'Не удалось настроить запуск вместе с Windows: {error}',
    'Fehlgeschlagen: {error}':
        'Ошибка: {error}',
    'Nur unter Windows.':
        'Только Windows.',
    'Einrichtung der Verknüpfung fehlgeschlagen: {error}':
        'Не удалось создать ярлык: {error}',
    'Verknüpfung erstellt: {path}':
        'Ярлык создан: {path}',
    'Aufgabe konnte nicht angelegt werden: {error}':
        'Не удалось создать задачу планировщика: {error}',
    'Verknüpfung konnte nicht angelegt werden: {error}':
        'Не удалось создать ярлык: {error}',
    'Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.':
        'Значок в области уведомлений недоступен ({error}) — сворачивание работает как обычно.',
    'Öffnen nur unter Windows: {path}':
        'Открытие работает только в Windows: {path}',
    'Kann {path} nicht öffnen: {error}':
        'Не удаётся открыть {path}: {error}',
    'Fenster öffnen':
        'Открыть окно',
    'Beenden':
        'Выход',
    'Hotkey: {keys}':
        'Горячая клавиша: {keys}',
    'Hotkey {keys} ({action}) nicht verfügbar: {why}.':
        'Горячая клавиша {keys} ({action}) недоступна: {why}.',
    '{n} Hotkey(s) nicht verfügbar – siehe Log.':
        'Недоступно горячих клавиш: {n} — см. журнал.',
    '– aus –':
        '– выкл. –',
    'Tasten drücken …':
        'Нажмите клавиши…',
    'Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus.':
        'Нажмите новое сочетание — Esc отменяет, Delete отключает горячую клавишу.',
    '{keys} ist schon „{action}“ – andere wählen.':
        '{keys} уже занято: «{action}» — выберите другое.',
    'aus':
        'выкл.',
    'an':
        'вкл.',
    'Hotkey {action}: {keys}.':
        'Горячая клавиша «{action}»: {keys}.',
    'Standard-Hotkeys wiederhergestellt.':
        'Горячие клавиши по умолчанию восстановлены.',
    'Strg':
        'Ctrl',
    'Taste „{key}“ geht nicht als Hotkey':
        'Клавишу «{key}» нельзя использовать как горячую',
    'Bitte mit Strg und/oder Alt kombinieren':
        'Сочетайте с Ctrl и/или Alt',
    'schon von einem anderen Programm belegt':
        'уже используется другой программой',
    'keine gültige Tastenkombination':
        'недопустимое сочетание клавиш',
    'Für „{map}“ gibt es kein Bild.':
        'Для «{map}» нет изображения.',
    'Bild konnte nicht geladen werden: {path} ({error})':
        'Не удалось загрузить изображение: {path} ({error})',
    'Map gewählt: {map}':
        'Выбрана карта: {map}',
    'Noch keine Map gewählt.':
        'Карта ещё не выбрана.',
    'Overlay eingeblendet.':
        'Оверлей показан.',
    'Overlay ausgeblendet.':
        'Оверлей скрыт.',
    '„{map}“ hat nur ein Layout.':
        'У «{map}» только одна раскладка.',
    'Layout manuell gewechselt':
        'раскладка изменена вручную',
    'Scanne den Bildschirm nach Map- oder Realm-Namen …':
        'Поиск названий карт или миров на экране…',
    'Testanzeige':
        'тестовый показ',
    'Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – nochmal drücken beendet den Test.':
        'Тест: оверлей на 10 с в обычном месте, с системными данными, «Сегодня» и музыкой (примерные значения, если данных нет) — нажмите снова, чтобы завершить тест.',
    'Links':
        'Слева',
    'Mittig':
        'По центру',
    'Rechts':
        'Справа',
    'Im Balken':
        'В полосе',
    'Abstand':
        'Отступ',
    'Zeile CPU (Temperatur, Last)':
        'Строка CPU (температура, нагрузка)',
    'Zeile GPU (Temperatur, Last)':
        'Строка GPU (температура, нагрузка)',
    'Zeile Hotspot / GPU-Speicher (HWiNFO)':
        'Строка хотспот / память GPU (HWiNFO)',
    'Zeile VRAM':
        'Строка VRAM',
    'Zeile RAM':
        'Строка RAM',
    'Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.':
        'Строка системных данных вкл./выкл. Предупреждения «ТРОТТЛИНГ CPU/GPU» показываются всегда.',
    'Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.':
        'Строка системных данных вкл./выкл. — хотспот и температура памяти доступны только с HWiNFO.',
    'Zeile in den Systemwerten an/aus.':
        'Строка системных данных вкл./выкл.',
    'Test beendet.':
        'Тест завершён.',
    'Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert).':
        'Диагностика скопирована в буфер обмена (также сохранена как diagnose.txt).',
    'Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü (Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey.':
        'Перетаскивайте любой элемент мышью (в игре или в предпросмотре): карта, сведения, системные данные, «Сегодня», ввод, музыка. Правый щелчок по элементу = меню (скрыть, сбросить позицию, закрепить), Ctrl+колесо мыши = размер. Затем «Готово» или горячая клавиша.',
    '{name} wieder an seinem üblichen Platz.':
        '{name} снова на обычном месте.',
    'Karte':
        'Карта',
    'Systemwerte':
        'Системные данные',
    'Musik':
        'Музыка',
    'Eingaben':
        'Ввод',
    'Verschieben aktiv – ziehen (rastet ein, Alt = frei), Pfeiltasten = fein, Ecke/Strg+Mausrad = Grösse, Rechtsklick = Menü':
        'Перемещение включено — тяните (с привязкой, Alt = свободно), стрелки = точно, угол/Ctrl+колесо = размер, правый щелчок = меню',
    'Position zurücksetzen':
        'Сбросить позицию',
    'Rückgängig':
        'Отменить',
    'Karte darf grösser als der Balken werden':
        'Карта может быть больше полосы',
    'Alle Maps gleich gross':
        'Все карты одного размера',
    'Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.':
        'Каждая карта вписывается в один и тот же квадрат: её длинная сторона равна значению ползунка размера, в том числе у широких карт. Изменения размера (ползунок, горячие клавиши, Ctrl+колесо) действуют тогда на все карты, а не только на показанную; собственные размеры отдельных карт не применяются. Запоминается для каждого размера окна.',
    'Realm und Map-Name im Kopf der Karte':
        'Мир и название карты в заголовке карточки',
    'Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.':
        'Выкл.: карточка не показывает ни мир, ни название карты – только изображение карты и строки. В классическом стиле название, нарисованное на изображении карты, обрезается.',
    'alle Maps':
        'все карты',
    'Karte füllt den Balken aus':
        'Карта заполняет полосу',
    'Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der Bildhöhe).':
        'Разрешает любой размер карты: если карта шире чёрной полосы, она остаётся у внешнего края полосы и заходит на картинку игры. Выкл.: карта никогда не шире полосы (около 31 % высоты при 3440×1440).',
    'Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.':
        'Карта растёт, пока не заполнит чёрную полосу слева направо (кроме отступа от края); ползунок размера тогда не действует. Высокая карта останавливается на высоте картинки.',
    'Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.':
        'Отменяет последнее изменение места или размера (карта, системные данные, музыка) — на этой странице также Ctrl+Z. Всё перетаскивание считается одним шагом.',
    'Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild 3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.':
        'Запоминает место и размер каждого элемента отдельно для каждого размера окна DBD (например, полный экран 3440×1440 и меньшее окно) и сам загружает их, как только DBD работает в этом размере.',
    'Nichts rückgängig zu machen.':
        'Нечего отменять.',
    'Position/Grösse rückgängig gemacht.':
        'Место/размер отменены.',
    'Position und Grösse je DBD-Fenstergrösse merken':
        'Запоминать место и размер для каждого размера окна DBD',
    'DBD-Fenster {size}: Layout für diese Grösse geladen.':
        'Окно DBD {size}: загружена раскладка для этого размера.',
    'DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.':
        'Окно DBD {size}: новый размер — отныне раскладка запоминается для него.',
    'Position zurückgesetzt (automatisch).':
        'Позиция сброшена (автоматически).',
    'keine Map':
        'нет карты',
    'ausgeblendet':
        'скрыто',
    'Menü offen':
        'открыто меню',
    'aktives Fenster ist {window}':
        'активное окно — {window}',
    'DBD-Fenster {w}×{h}':
        'Окно DBD {w}×{h}',
    'Bildschirm':
        'экран',
    'Overlay sichtbar bei {pos} über {src}.':
        'Оверлей виден в {pos} поверх {src}.',
    'Overlay pausiert: {reason}.':
        'Оверлей на паузе: {reason}.',
    '{text} – Details in fogscout.log':
        '{text} — подробности в fogscout.log',
    '{text} ({n}× seit {since}) – Details in fogscout.log':
        '{text} ({n}× с {since}) — подробности в fogscout.log',
    'Erkennung neu gestartet ({n}/{total})':
        'Распознавание перезапущено ({n}/{total})',
    'Map-Banner gefunden, lese …':
        'Баннер карты найден, чтение…',
    'automatisch erkannt ({p})':
        'распознано автоматически ({p})',
    'Layout {n} ({p})':
        'Раскладка {n} ({p})',
    'Rundentimer gestartet.':
        'Таймер раунда запущен.',
    'Rundentimer gestoppt: {time}.':
        'Таймер раунда остановлен: {time}.',
    'Erkannt: {map} – gelesen „{name}“ / „{realm}“':
        'Распознано: {map} — прочитано «{name}» / «{realm}»',
    'Layout unsicher – falls falsch: Layout-Knopf oder {keys}.':
        'Раскладка неуверенная — если неверно: кнопка раскладки или {keys}.',
    'Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner gibt es nur am Rundenstart, und die Lesung war nicht eindeutig.':
        'Посреди раунда прочитано «{name}» / «{realm}» (ближе всего: {map}) — пропущено: баннеры карт появляются только в начале раунда, а чтение было неоднозначным.',
    'Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen oder mit „Zuordnen …“ dauerhaft zuordnen.':
        'Баннер виден, но карта неизвестна: «{text}». Выберите карту вручную или назначьте её навсегда через «Назначить…».',
    'Runde vorbei ({reason}) – Overlay ausgeblendet.':
        'Раунд окончен ({reason}) — оверлей скрыт.',
    'Runde vorbei ({reason}).':
        'Раунд окончен ({reason}).',
    'Menü offen – Overlay pausiert.':
        'Открыто меню — оверлей на паузе.',
    'Zurück im Spiel – Overlay wieder sichtbar.':
        'Снова в игре — оверлей снова виден.',
    'Die Erkennung ist abgestürzt – Details in fogscout.log':
        'Распознавание аварийно завершилось — подробности в fogscout.log',
    'Die Erkennung ist abgestürzt:':
        'Распознавание аварийно завершилось:',
    'Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.':
        'Распознавание аварийно завершилось — перезапустите Fog Scout.',
    'Nichts gefunden':
        'Ничего не найдено',
    'Runde gilt jetzt für {map} (vorher {old}).':
        'Раунд теперь засчитан для {map} (раньше: {old}).',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird nichts gespeichert.':
        'Не удалось прочитать settings.json ({error}) — загружены значения по умолчанию. До перезапуска ничего не сохраняется.',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als settings.json.broken daneben.':
        'Не удалось прочитать settings.json ({error}) — загружены значения по умолчанию, старый файл сохранён как settings.json.broken.',
    'Scan fehlgeschlagen: {error}':
        'Ошибка сканирования: {error}',
    'per Scan gefunden: „{text}“':
        'найдено сканированием: «{text}»',
    'Scan ({s} s): {map}':
        'Сканирование ({s} с): {map}',
    'Realm „{realm}“ hat nur diese Map':
        'В мире «{realm}» только эта карта',
    'Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.':
        'Сканирование: найден мир «{realm}» — выберите карту в списке.',
    'Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.':
        'Сканирование ({s} с): на экране нет названия карты или мира.',
    'Ergebnisbildschirm':
        'экран результатов',
    'Lobby/Menü':
        'лобби/меню',
    'Ladebildschirm':
        'экран загрузки',
    'Clip wird geladen …':
        'Загрузка клипа…',
    'Vorschaubild und Zeitleiste kommen aus der Aufnahme.':
        'Изображение предпросмотра и шкала времени читаются из записи.',
    '{n} von {total} Bildern':
        'Кадров: {n} из {total}',
    'Lädt länger als erwartet – das Fenster ist trotzdem bedienbar.':
        'Дольше, чем ожидалось — окно всё равно работает.',
    'DBD wurde geschlossen':
        'DBD закрыта',
    'Menü/Lobby (Mauszeiger lange sichtbar)':
        'меню/лобби (указатель мыши долго виден)',
    'keine Map angezeigt':
        'карта не показана',
    'Runde vorbei ({reason})':
        'раунд окончен ({reason})',
    'wartet, bis du im Match bist (Map manuell gewählt)':
        'ожидание, пока вы не окажетесь в матче (карта выбрана вручную)',
    'Menü offen – Overlay pausiert':
        'открыто меню — оверлей на паузе',
    'im Match':
        'в матче',
    'Ausblenden nach der Runde aus':
        'скрытие после раунда выключено',
    'Mauszeiger-Hinweis aus':
        'признак указателя мыши выключен',
    'Mauszeiger-Hinweis ab dem nächsten Map-Banner':
        'признак указателя мыши — со следующего баннера карты',
    'Mauszeiger: –':
        'указатель мыши: –',
    'Mauszeiger sichtbar':
        'указатель мыши виден',
    'Mauszeiger verborgen':
        'указатель мыши скрыт',
    'Runde vorbei – wartet auf die nächste Map':
        'раунд окончен — ожидание следующей карты',
    'Automatische Erkennung ist aus':
        'Автоматическое распознавание выключено',
    'DBD ist minimiert':
        'DBD свёрнута',
    'DBD gefunden ({w}×{h}) – warte auf Map-Banner':
        'DBD найдена ({w}×{h}) — ожидание баннера карты',
    'DBD nicht gefunden – Erkennung startet, sobald DBD läuft':
        'DBD не найдена — распознавание начнётся, когда DBD запустится',
    'Bildschirmaufnahme fehlgeschlagen: {error}':
        'Ошибка захвата экрана: {error}',
    'Aufnahme ist schwarz – DBD im Modus „Fenster-Vollbild“ betreiben':
        'Захват чёрный — запускайте DBD в режиме «Оконный полноэкранный»',
    'Fensteraufnahme nicht möglich, nutze Bildschirmaufnahme ({error})':
        'Захват окна невозможен, используется захват экрана ({error})',
    'DBD im Hintergrund – Fensteraufnahme aktiv: die Map wird auch erkannt, wenn andere Fenster darüber liegen.':
        'DBD в фоне — активен захват окна: карта распознаётся, даже если её закрывают другие окна.',
    'Rundenende-Erkennung für die gewählte Map ist jetzt aktiv.':
        'Распознавание конца раунда для выбранной карты теперь активно.',
    'Mauszeiger war beim Map-Banner sichtbar – Menü-Erkennung per Mauszeiger ist für diese Runde aus.':
        'При баннере карты был виден указатель мыши — распознавание меню по указателю в этом раунде выключено.',
    'Map zuordnen':
        'Назначить карту',
    'Gelesen: „{text}“':
        'Прочитано: «{text}»',
    'Welche Map war das? Der Name wird künftig automatisch erkannt.':
        'Какая это была карта? Отныне название будет распознаваться автоматически.',
    'Bitte eine Map auswählen.':
        'Выберите карту.',
    'Abbrechen':
        'Отмена',
    '„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).':
        '«{text}» теперь распознаётся как {map} (своё назначение).',
    'zugeordnet: „{text}“':
        'назначено: «{text}»',
    'Der gelesene Text ist zu kurz.':
        'Прочитанный текст слишком короткий.',
    'Unbekannte Map.':
        'Неизвестная карта.',
    '„{text}“ ist schon der Name von {map}.':
        '«{text}» уже является названием {map}.',
    'Kartenbild hinzufügen':
        'Добавить изображение карты',
    'eigenes Bild':
        'своё изображение',
    'Kartenbild gespeichert: {path}':
        'Изображение карты сохранено: {path}',
    'Eigenes Kartenbild für {map} gespeichert: {path}':
        'Своё изображение карты {map} сохранено: {path}',
    'wird ab jetzt automatisch erkannt.':
        'отныне распознаётся автоматически.',
    'Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.':
        'Своё изображение карты {map} удалено — снова используется встроенное.',
    'Bitte den Namen der Map eingeben.':
        'Введите название карты.',
    '„{name}“ gibt es schon ({map}) – dann „Bild einer vorhandenen Map ersetzen“ wählen.':
        '«{name}» уже существует ({map}) — выберите вместо этого «Заменить изображение существующей карты».',
    'Noch kein Bild gewählt (PNG, JPG, WebP, GIF)':
        'Изображение ещё не выбрано (PNG, JPG, WebP, GIF)',
    'Für welche Map?':
        'Для какой карты?',
    'Ergebnis':
        'Результат',
    'Eigenes Bild löschen':
        'Удалить своё изображение',
    'Speichern':
        'Сохранить',
    'Bilder':
        'Изображения',
    'Kartenbild wählen':
        'Выбрать изображение карты',
    'Für diese Map lässt sich kein Bild speichern.':
        'Для этой карты нельзя сохранить изображение.',
    'Erst ein Bild wählen.':
        'Сначала выберите изображение.',
    'Das ist kein lesbares Bild: {error}':
        'Это не читаемое изображение: {error}',
    'Bild konnte nicht verarbeitet werden: {error}':
        'Не удалось обработать изображение: {error}',
    'Speichern fehlgeschlagen: {error}':
        'Ошибка сохранения: {error}',
    'Eigenes Bild für „{map}“ löschen?':
        'Удалить своё изображение для «{map}»?',
    'Löschen fehlgeschlagen: {error}':
        'Ошибка удаления: {error}',
    'Bild wählen …':
        'Выбрать изображение…',
    'Bild einer vorhandenen Map ersetzen':
        'Заменить изображение существующей карты',
    'Neue Map (fehlt im Programm)':
        'Новая карта (нет в программе)',
    'Name':
        'Название',
    'Name so, wie er im Map-Banner steht – dann wird die Map automatisch erkannt.':
        'Название, как на баннере карты, — тогда карта распознаётся автоматически.',
    'Hintergrund entfernen (Dunkelblau und Graulila der Community-Karten) und Rand abschneiden':
        'Удалить фон (тёмно-синий и серо-фиолетовый у карт сообщества) и обрезать рамку',
    'Ordner öffnen':
        'Открыть папку',
    'Animiertes GIF: wird unverändert übernommen.':
        'Анимированный GIF: используется без изменений.',
    'Wird gestartet …':
        'Запуск…',
    'Version {version}':
        'Версия {version}',
    'Lade Maps …':
        'Загрузка карт…',
    'Bereite Overlay vor …':
        'Подготовка оверлея…',
    'Baue Oberfläche …':
        'Построение интерфейса…',
    'Starte Erkennung …':
        'Запуск распознавания…',
    'Öffne Fenster …':
        'Открытие окна…',
    'Fog Scout ist bereit.':
        'Fog Scout готов.',
    'Automatische Erkennung':
        'Автоматическое распознавание',
    'Aufnahmen mit OBS':
        'Запись с OBS',
    'Lobby-Meldung':
        'Уведомление о лобби',
    'Systemwerte im Spiel':
        'Системные данные в игре',
    '„Heute“ im Spiel':
        '«Сегодня» в игре',
    'Musik im Spiel':
        'Музыка в игре',
    'Spotify „Als nächstes“':
        'Spotify «Далее»',
    'YouTube-Upload':
        'Загрузка на YouTube',
    '{name} eingeschaltet.':
        '{name}: включено.',
    '{name} ausgeschaltet.':
        '{name}: выключено.',
    'Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.':
        'Считывает карту с баннера при начале матча и показывает её. Выкл.: только вручную (сканирование, выбор карты). Тот же флажок есть в «Настройки → Распознавание».',
    'OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'OBS записывает каждый раунд: старт при баннере карты, стоп в конце раунда. Выкл.: никаких новых записей и клипов F8 — идущая запись заканчивается с раундом как обычно. Всё остальное в «Настройки → Записи».',
    'Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD nicht vorne ist“ bleiben unter Einstellungen → Meldungen.':
        'Звук и окно уведомления, как только DBD нашла лобби. Напоминание об отсчёте и «только когда DBD не на переднем плане» остаются в «Настройки → Уведомления».',
    'Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.':
        'Карточка с температурой, нагрузкой и памятью CPU/GPU в чёрной полосе. При включении возвращается туда, где была в последний раз; позиция и строки — в «Оверлей → Системные данные».',
    'Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.':
        'Карточка «Сегодня» в игре: раунды, время игры, ср. убийства/побеги, часы. Позиция — в «Оверлей → Сегодня».',
    'Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position und Aussehen unter Overlay → Musik.':
        'Музыкальная карточка «Сейчас играет» в игре (название, исполнитель, обложка из медиаэлементов Windows). Позиция и вид — в «Оверлей → Музыка».',
    'Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → Verbindungen → Spotify.':
        'Список «Далее» из Spotify на музыкальной карточке. Client ID и вход — в «Настройки → Подключения → Spotify».',
    'Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → Verbindungen → YouTube.':
        'Новые клипы (F8, редактор) сами загружаются на YouTube. Выкл.: в очередь ничего нового не добавляется — то, что уже в очереди, догружается; раунды по-прежнему загружаются через правый щелчок. «Настройки → Подключения → YouTube».',
    'Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.':
        'Показать или скрыть инструменты поиска неполадок: текущее состояние распознавания конца раунда, отладочные изображения, сканирование экрана.',
    'Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein (F1–F12, Numpad, Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne ist). Esc bricht ab, Entf schaltet den Hotkey aus.':
        'Щёлкните и нажмите новое сочетание: Ctrl/Alt + клавиша или одна клавиша (F1–F12, цифровой блок, Pause, Scroll Lock, Insert, Home, End, Page Up/Down — работает только когда DBD на переднем плане). Esc отменяет, Delete отключает горячую клавишу.',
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
        'Работает только когда DBD на переднем плане — сама DBD больше не получает {keys} (не назначено в DBD?).',
    'Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – weniger Sprachen, weniger Verwechslungen.':
        'Распознавать названия карт на этом языке игры. Отмечайте только языки, на которых играете — меньше языков, меньше путаницы.',
    'Meldungen der Art „{category}“ im Log anzeigen.':
        'Показывать в журнале сообщения «{category}».',
    'Karte ausblenden (die automatische Erkennung läuft weiter).':
        'Скрыть карту (автоматическое распознавание продолжает работать).',
    'Karte wieder einblenden.':
        'Снова показать карту.',
    'Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.':
        'Распознавание не было уверено в раскладке — если она неверна, переключите здесь.',
    'Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II gibt es seit Patch 8.6.0 nur noch in Custom Games.':
        'Переключает на следующую раскладку этой карты (например, Coal Tower ↔ Coal Tower II). С патча 8.6.0 раскладки начиная со II существуют только в своих играх.',
    'Test sofort beenden.':
        'Завершить тест сейчас.',
    'Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – an den eingestellten Stellen, auch ohne DBD. Nochmal drücken beendet den Test.':
        'Показывает на 10 с всё, что оверлей показывает в матче — карту, системные данные, «Сегодня» и музыку (примерные значения, если данных нет) — на своих местах, даже без DBD. Нажмите снова, чтобы завершить тест.',
    'Verschieben beenden.':
        'Прекратить перемещение.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die automatische Erkennung das Banner verpasst hat.':
        'Сразу ищет на всём экране название карты или мира — на случай, если автоматическое распознавание пропустило баннер.',
    'Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon eingetragen, der Hintergrund wird automatisch entfernt.':
        'Создать своё изображение для этой неизвестной карты — название и мир уже заполнены, фон удаляется автоматически.',
    'Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal zuordnen – danach wird er automatisch erkannt.':
        'Прочитанное название относится к существующей карте (например, написано иначе)? Назначьте его один раз — после этого оно распознаётся автоматически.',
    'Hinweis ausblenden.':
        'Скрыть это уведомление.',
    'Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map anlegen. Rand und Hintergrund werden automatisch entfernt.':
        'Выберите своё изображение для карты: замените существующее или создайте новую карту. Рамка и фон удаляются автоматически.',
    'Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).':
        'Вернуть позицию на «автоматически» (на ультрашироком мониторе — в левой чёрной полосе).',
    'Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.':
        'На широких мониторах карта остаётся внутри своей чёрной полосы и при необходимости уменьшается. Если она размещена над серединой игры, ограничений нет. Без чёрных полос рядом с картинкой игры (16:9, например 1920×1080) варианты полосы недоступны.',
    'Karte ausblenden, solange ein anderes Fenster (Browser, Discord …) im Vordergrund ist.':
        'Скрывать карту, пока на переднем плане другое окно (браузер, Discord…).',
    'Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder tragen den Namen schon selbst.':
        'Дополнительная строка с названием над картой — большинство изображений карт уже сами показывают название.',
    'Zeit seit dem Einblenden der Karte, gross unter der Karte.':
        'Время с появления карты, крупно под картой.',
    'Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen Spielszenen.':
        'Выкл.: карта лежит на тёмном прямоугольнике — легче читать на ярких сценах игры.',
    'Liest das Map-Banner am Match-Anfang und blendet die passende Karte ein. Aus: Map nur von Hand wählen.':
        'Считывает баннер карты в начале матча и показывает подходящую карту. Выкл.: карта выбирается только вручную.',
    'Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).':
        'Скрывает карту после раунда (экран результатов, лобби, экран загрузки, DBD закрыта).',
    'Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach wieder.':
        'Карта исчезает, пока в игре виден указатель мыши (меню ESC), и потом возвращается.',
    'Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im Hintergrund ist.':
        'Захват окна как в OBS: распознаёт баннер, даже когда DBD закрыта. Только пока DBD в фоне.',
    'Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – nur zur Fehlersuche, kostet Speicherplatz.':
        'Сохраняет прочитанные баннеры и маленькие изображения раунда в папку debug/ — только для поиска неполадок, занимает место на диске.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.':
        'Сразу ищет на всём экране название карты или мира.',
    'Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die Zwischenablage – zum Weitergeben bei Problemen.':
        'Копирует технические сведения (окно, оверлей, последние проверки конца раунда) в буфер обмена — чтобы передать, если что-то пошло не так.',
    'Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).':
        'Измеряет пинг до всех регионов AWS (UDP-маяк Amazon GameLift).',
    'Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei ein (fragt nach Administratorrechten).':
        'Разрешить только выбранные регионы — остальные добавляются в файл hosts Windows (запрашивает права администратора).',
    'Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder erlaubt.':
        'Удаляет записи программы из файла hosts — все регионы снова разрешены.',
    'Log-Anzeige leeren (die Log-Datei bleibt).':
        'Очистить окно журнала (файл журнала остаётся).',
    'Öffnet fogscout.log mit allen Details.':
        'Открывает fogscout.log со всеми подробностями.',
    'Dunkle oder helle Darstellung des Steuerfensters.':
        'Тёмный или светлый вид окна управления.',
    'Alle Hotkeys auf die Voreinstellung zurücksetzen.':
        'Сбросить все горячие клавиши на значения по умолчанию.',
    'Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.':
        'При сворачивании окно прячется в область уведомлений; двойной щелчок по значку возвращает его.',
    'Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie überschrieben.':
        'При запуске через ярлык загружает новейшую версию с GitHub. Ваши изменения никогда не перезаписываются.',
    'Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt gemeldet).':
        'Удалить все свои назначения карт (названия снова будут сообщаться как неизвестные).',
    'Öffnet den Ordner mit den mitgelieferten Kartenbildern.':
        'Открывает папку со встроенными изображениями карт.',
    'PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.':
        'Выберите PNG, JPG, WebP или GIF — например, оригинал с фоном.',
    'Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses Layouts). Löschen stellt das Original wieder her.':
        'Ваше изображение заменяет встроенное изображение этой карты (или этой раскладки). Удаление восстанавливает оригинал.',
    'Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist wie im Map-Banner.':
        'Создаёт новую карту. Она распознаётся, если название написано как на баннере карты.',
    'Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.':
        'Открывает папку user_maps со своими изображениями карт.',
    'Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.':
        'Удаляет ваше изображение для выбранной карты — снова используется встроенное.',
    'Bild umwandeln und speichern; die Karte wird sofort angezeigt.':
        'Преобразовать и сохранить изображение; карта сразу показывается.',
    'Schliessen, ohne etwas zu ändern.':
        'Закрыть без изменений.',
    'Macht Dunkelblau (#282a42) und Graulila (#535781) der Community-Karten transparent, schneidet den gleichfarbigen Rand ab und bringt das Bild auf 1280 px Höhe.':
        'Делает тёмно-синий (#282a42) и серо-фиолетовый (#535781) цвета карт сообщества прозрачными, обрезает рамку того же цвета и масштабирует изображение до высоты 1280 px.',
    '? unsicher – {keys} = falsch':
        '? неуверенно — {keys} = неверно',
    'Falsch erkannt':
        'Не та карта',
    'Stimmt':
        'Верно',
    'Unsicher erkannt: {map} (gelesen „{name}“)':
        'Неуверенное распознавание: {map} (прочитано «{name}»)',
    'Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder „Falsch erkannt“.':
        'Неуверенное распознавание: {map} — прочитано «{name}», совпадение {fit}. Если неверно: {keys} или «Не та карта».',
    '{map} bestätigt.':
        '{map} подтверждена.',
    'Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet.':
        'Нечего отбрасывать: нет показанной автоматически распознанной карты.',
    'Verworfen: {map} – die Runde wird nicht gezählt.':
        'Отброшено: {map} — раунд не засчитывается.',
    'Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).':
        'Распознанная карта неверна: скрыть карту, сбросить таймер, раунд не засчитывается. Работает и в игре горячей клавишей (по умолчанию Ctrl+Alt+X).',
    'Die Map stimmt – Hinweis „unsicher“ ausblenden.':
        'Карта верна — скрыть пометку «неуверенно».',
    'als falsch verworfen':
        'отброшено как неверное',
    'Ping {ms} ms':
        'пинг {ms} мс',
    'Ø Kills':
        'Ср. убийства',
    '4K':
        '4K',
    'Entkommen':
        'Побеги',
    'entkommen':
        'сбежал',
    'tot':
        'погиб',
    'aufgegeben':
        'сдался',
    'verlassen':
        'вышел',
    'Stats-Seite öffnen, wenn DBD beendet wird':
        'Открывать страницу статистики после закрытия DBD',
    'Stats-Seite öffnen':
        'Открыть страницу статистики',
    '⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden („Diagnose kopieren“).':
        '⚠ Неизвестный статус на странице статистики: {list} — не учитывается. Сообщите об этом («Копировать диагностику»).',
    '⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die letzten 30. Seite öfter öffnen.':
        '⚠ Пропуск: матчи между {start} и {end} могут отсутствовать — страница показывает только последние 30. Открывайте её чаще.',
    '⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.':
        '⚠ {n}× карта не совпала с распознанной, последний раз {when}: распознано {ours}, страница говорит {theirs}.',
    "⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf „Skript installieren“ klicken und in Tampermonkey bestätigen.":
        "⚠ Юзерскрипт устарел (версия {old}, актуальная {new}) — в строке «Настроить в браузере» нажмите «Установить скрипт» и подтвердите в Tampermonkey.",
    'Stats-Seite konnte nicht geöffnet werden: {error}':
        'Не удалось открыть страницу статистики: {error}',
    'DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches.':
        'DBD закрыта — страница статистики открыта; юзерскрипт сохраняет матчи.',
    'Userscript nicht gefunden: {error}':
        'Юзерскрипт не найден: {error}',
    'Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen (Strg+A, Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.':
        'Юзерскрипт скопирован в буфер обмена. В Tampermonkey: «Создать новый скрипт» → заменить всё (Ctrl+A, Ctrl+V) → Сохранить. Затем откройте stats.deadbydaylight.com и войдите.',
    'Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.':
        'Официальные данные матчей: прочитано матчей — {n}, новых — {new}; файл удалён.',
    'Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite zeigt nur die letzten 30).':
        'Официальные данные матчей: матчи между {start} и {end} могут отсутствовать (страница показывает только последние 30).',
    '{name} gelesen, aber nicht gelöscht: {error}':
        '{name} прочитан, но не удалён: {error}',
    '{name} ist keine Match-Datei von Fog Scout – bleibt liegen.':
        '{name} — не файл матчей Fog Scout; оставлен как есть.',
    'Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. Bitte melden.':
        'Неизвестный статус на странице статистики: «{status}» — не учитывается в убийствах/побегах. Сообщите об этом.',
    'Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie während DBD läuft.':
        'Когда вы закрываете DBD хотя бы после одного раунда, программа открывает stats.deadbydaylight.com в браузере. Юзерскрипт сохраняет последние 30 матчей; программа читает их и удаляет файл. Никогда — пока DBD запущена.',
    'Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, alles ersetzen und speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – keine Konto- oder Login-Daten – und schickt nichts irgendwohin.':
        'Копирует юзерскрипт в буфер обмена. В Tampermonkey «Создать новый скрипт», заменить всё и сохранить. Он читает только список матчей, который страница загружает сама — без данных аккаунта и входа — и никуда ничего не отправляет.',
    'Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches gleich danach an.':
        'Открывает stats.deadbydaylight.com сейчас. С установленным юзерскриптом матчи появятся сразу после этого.',
    'Vom Programm erkannt: {seen} von {n} ({share})':
        'Распознано программой: {seen} из {n} ({share})',
    'Nicht erkannt (oder das Programm lief nicht): {list}':
        'Не распознано (или программа не работала): {list}',
    'Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = später)':
        'Конец раунда распознан: медиана {off} относительно конца на странице (раунды: {n}; + = позже)',
    '{n} Mio.':
        '{n} млн',
    'Ø BP':
        'Ср. BP',
    '{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.':
        '{n} × матч пересекается с раундом — считается только раунд.',
    '✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '✓ {n} × конец раунда не распознан, но засчитан с длительностью со страницы статистики.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, Escapes und Bloodpoints laut stats.deadbydaylight.com, sobald eine Runde dort zugeordnet ist.':
        'Раунды от баннера карты до конца раунда (от 1 мин), хранятся только локально. Убийства, побеги и очки крови — со stats.deadbydaylight.com, как только раунд связан там с матчем.',
    '{n}× Abandon':
        'сдач: {n}×',
    'Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer wählen, „Zuordnen“ – gilt auch rückwirkend.':
        'Наряд или новый убийца показан под своим именем? Выберите строку, укажите убийцу, «Назначить» — действует и для прошлых раундов.',
    'Abgleich mit der Stats-Seite':
        'Сверка со страницей статистики',
    'Noch keine offiziellen Daten.':
        'Официальных данных пока нет.',
    'sofort':
        'сразу',
    'HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.':
        'HWiNFO не запущен: нет температуры CPU, мощности CPU и FPS.',
    'Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in dieser Runde.':
        'Системные данные: HWiNFO не запущен — в этом раунде нет температуры CPU, мощности CPU и FPS.',
    'Vorwoche {value}':
        'прошлая неделя: {value}',
    '{n} Pkt.':
        '{n} п.',
    'Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.':
        'С понедельника до сейчас против прошлой недели (пн–вс); свои игры и фарм не учитываются.',
    'Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).':
        'Резервная копия: {files} скопировано в {folder}/ (хранятся последние {n} копий).',
    '{n} Dateien, zuletzt {day}':
        'Файлов: {n}, последний {day}',
    '1 Datei, zuletzt {day}':
        '1 файл, последний {day}',
    'behalten (nie aufgeräumt)':
        'сохранено (никогда не удаляется)',
    'wartet auf den YouTube-Upload':
        'ожидает загрузки на YouTube',
    'auf YouTube':
        'на YouTube',
    'Karte im Spiel':
        'Карта в игре',
    'OBS läuft nicht, oder sein WebSocket-Server ist aus':
        'OBS не запущен или его WebSocket-сервер выключен',
    'OBS antwortet nicht':
        'OBS не отвечает',
    'OBS hat die Verbindung getrennt':
        'OBS закрыл соединение',
    'noch keine':
        'пока нет',
    'Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}':
        'Ежедневная копия rounds.jsonl и official.jsonl в {folder}/ (только при изменениях, последние {n} копий каждого файла; ещё одна перед «Удалить все раунды»): {state}',
    'Verstanden':
        'Понятно',
    'Offizielle Match-Daten':
        'Официальные данные матчей',
    "1. Tampermonkey im Browser installieren (Chrome/Edge: in den Details der Erweiterung „Allow User Scripts“ einschalten).\n2. „Skript installieren“ klicken und in Tampermonkey bestätigen. Oder „Skript kopieren“ und dort als neues Skript einfügen und speichern.\n3. Auf stats.deadbydaylight.com anmelden.\nBeim Öffnen der Seite kommen neue Matches von selbst dazu (die letzten 30).":
        "1. Установите Tampermonkey в браузере (Chrome/Edge: включите «Allow User Scripts» в сведениях о расширении).\n2. Нажмите «Установить скрипт» и подтвердите в Tampermonkey. Или «Копировать скрипт», вставьте его там как новый скрипт и сохраните.\n3. Войдите на stats.deadbydaylight.com.\nПри открытии страницы новые матчи добавляются сами (последние 30).",
    'Alle Matches neu speichern':
        'Сохранить все матчи заново',
    'Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn keines neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.':
        'Открывает страницу статистики, чтобы юзерскрипт ещё раз сохранил последние 30 матчей, хотя новых нет — после новой установки или если файл потерялся.',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "Страница статистики открывается в браузере. Юзерскрипт (версия {n} или новее) ещё раз сохраняет последние 30 матчей, хотя новых нет; программа сразу их забирает — известные учитываются один раз. Если файл не появился: консоль браузера (F12) покажет, работает ли скрипт. Старые юзерскрипты: сначала нажмите «Установить скрипт».",
    'Verlauf':
        'Тренд',
    'Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer Säule zeigt Wert und Anzahl der Runden.':
        'Только раунды, связанные с матчем на странице статистики. Наведите на столбец, чтобы увидеть его значение и число раундов.',
    'Killer – Ø Kills {per}':
        'Убийца — ср. убийства {per}',
    'Survivor – entkommen {per}':
        'Выживший — побеги {per}',
    'pro Stunde':
        'в час',
    'pro Tag':
        'в день',
    'pro Woche':
        'в неделю',
    'KW {n}':
        'Н{n}',
    '{when}: Ø {kills} Kills · {n} Runden':
        '{when}: ср. {kills} убийств · раунды: {n}',
    '{when}: {share} entkommen · {n} Runden':
        '{when}: побеги {share} · раунды: {n}',
    'Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.':
        'В этой выборке нет раундов за убийцу с официальными данными.',
    'Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.':
        'В этой выборке нет раундов за выжившего с официальными данными.',
    'Ø {kills} Kills':
        'ср. {kills} убийств',
    '{share} entkommen':
        'побеги: {share}',
    'Meldung, wenn Match-Daten eingelesen und gelöscht wurden':
        'Сообщать, когда данные матчей прочитаны и удалены',
    'Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange DBD im Vordergrund ist. Im Log steht es immer.':
        'Ненадолго показывает внизу справа, сколько матчей прочитано и что файл удалён — не пока DBD на переднем плане. В журнале это есть всегда.',
    '{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.':
        'Прочитано матчей: {n}, из них новых: {new}. Файл удалён.',
    '{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.':
        '{name} прочитан, но не удалось его удалить — подробности в журнале.',
    'Links oben (über der Karte)':
        'Вверху слева (над картой)',
    'Rechts oben':
        'Вверху справа',
    'GPU: {name}':
        'GPU: {name}',
    'GPU: keine NVIDIA-Karte gefunden':
        'GPU: видеокарта NVIDIA не найдена',
    'CPU-Temperatur: aus HWiNFO':
        'Температура CPU: из HWiNFO',
    'Systemwerte (CPU/GPU-Temperatur, Auslastung, VRAM, RAM)':
        'Системные данные (температура и нагрузка CPU/GPU, VRAM, RAM)',
    'nach Map':
        'по картам',
    'nach Killer':
        'по убийцам',
    'GPU Ø °C':
        'GPU ср. °C',
    'GPU max':
        'GPU макс.',
    'CPU Ø °C':
        'CPU ср. °C',
    'CPU max':
        'CPU макс.',
    'GPU Ø Last':
        'GPU ср. нагрузка',
    'Ø Watt':
        'Ср. ватт',
    'Noch keine Systemwerte in dieser Auswahl (Tab Overlay → Systemwerte einschalten).':
        'В этой выборке пока нет системных данных (вкладка «Оверлей» → включить системные данные).',
    'GPU DROSSELT (TEMP.)':
        'ТРОТТЛИНГ GPU (ТЕМП.)',
    'GPU DROSSELT (HW)':
        'ТРОТТЛИНГ GPU (HW)',
    'Hotspot max {v} °C':
        'хотспот макс. {v} °C',
    'Hotspot max':
        'Хотспот макс.',
    'GPU-Temperatur – Ø {per}':
        'Температура GPU — среднее {per}',
    'Noch keine GPU-Temperaturen in dieser Auswahl.':
        'В этой выборке пока нет температур GPU.',
    '{when}: Ø {avg} °C · max {max} °C · {n} Runden':
        '{when}: ср. {avg} °C · макс. {max} °C · раунды: {n}',
    'Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief (nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen HWiNFO.':
        'Только раунды с включённым показом системных значений. Троттлинг: секунды, когда GPU работал медленнее из-за нагрева или оборудования (только NVIDIA). «–»: не записано — для температуры CPU и FPS нужен HWiNFO.',
    'Eigene Position (mit der Maus verschieben)':
        'Своя позиция (тянуть мышью)',
    'SYSTEMWERTE':
        'СИСТЕМНЫЕ ДАННЫЕ',
    'Direkt über der Karte (wandert mit)':
        'Прямо над картой (движется вместе с ней)',
    'Schriftgrösse':
        'Размер шрифта',
    'Übersicht':
        'Обзор',
    'Aktuelle Map':
        'Текущая карта',
    'Rundenzeit':
        'Время раунда',
    'läuft':
        'идёт',
    'letzte Runde':
        'последний раунд',
    '4K: {n} von {total}':
        '4K: {n} из {total}',
    '{n} Survivor-Runden':
        'Раунды за выжившего: {n}',
    '{n} normal':
        'обычных: {n}',
    '{n} Farming-Runden · Ø {bp} BP':
        'Фарм-раунды: {n} · ср. {bp} BP',
    'Spielzeit heute: {time}':
        'Сыграно сегодня: {time}',
    'Systemwerte sind aus (Tab Overlay → Systemwerte).':
        'Системные данные выключены (вкладка «Оверлей» → «Системные данные»).',
    'Systemwerte gibt es nur unter Windows.':
        'Системные данные доступны только в Windows.',
    'Erscheinen, sobald DBD läuft.':
        'Появятся, как только DBD запустится.',
    'OK':
        'OK',
    '4 Kills · leer = weniger als {n} Runden':
        '4 убийства · пусто = меньше {n} раундов',
    'Killer × Map – Ø Kills laut Stats-Seite':
        'Убийца × карта — ср. убийства со страницы статистики',
    'Maps – am häufigsten gespielt':
        'Карты — чаще всего',
    'Median {time}':
        'медиана {time}',
    'Noch keine Killer-Runde mit Ergebnis von der Stats-Seite.':
        'Пока нет раундов за убийцу с результатом со страницы статистики.',
    '{map} · {killer}: Ø {kills} Kills ({n} Runden)':
        '{map} · {killer}: ср. {kills} убийств (раунды: {n})',
    '{n} Matches':
        'Матчи: {n}',
    '{time} gespielt':
        'Сыграно: {time}',
    'Ø Bloodpoints':
        'Ср. очки крови',
    'Ø Rundendauer':
        'Ср. длительность раунда',
    'Anzeigen':
        'Показать',
    'Kartenbild nicht lesbar: {error}':
        'Изображение карты не читается: {error}',
    'Keine Map gewählt':
        'Карта не выбрана',
    'Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match wieder.':
        'Показывает выбранную карту в оверлее сейчас — со следующего матча снова работает распознавание.',
    'Ziehen, um den Kasten zu verschieben':
        'Тяните, чтобы переместить этот блок',
    'Anordnung zurücksetzen':
        'Сбросить расположение',
    'Die Kästen der Seiten lassen sich am Griff rechts im Titel verschieben.':
        'Блоки страниц можно перемещать за ручку справа от заголовка.',
    'Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die Navigation links wieder in die ursprüngliche Reihenfolge.':
        'Возвращает блоки всех страниц, ряды вкладок (Статистика, Оверлей) и навигацию слева в исходный порядок.',
    'Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der du Dead by Daylight spielst (mehrere gehen).':
        'Программа читает название карты с изображения при начале матча. Отметьте язык, на котором вы играете в Dead by Daylight (можно несколько).',
    'Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.':
        'Карта появляется сама при начале матча и исчезает после раунда. «автоматически» помещает её в чёрную полосу рядом с картинкой игры (ультраширокий монитор) или рядом с окном DBD.',
    'Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle Tasten findest du später unter Einstellungen.':
        'Самые важные клавиши — щёлкните, чтобы изменить, затем нажмите новое сочетание. Все клавиши потом есть в «Настройки».',
    'Einrichtung starten':
        'Начать настройку',
    'Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position und die wichtigsten Tasten.':
        'Снова открывает настройку первого запуска: язык игры, позиция оверлея и самые важные клавиши.',
    'Suchen (Strg+F)':
        'Поиск (Ctrl+F)',
    'Strg+F':
        'Ctrl+F',
    'Suchen: Einstellung, Seite, Map, Aktion, Runde …':
        'Поиск: настройка, страница, карта, действие, раунд…',
    'Pfeiltasten wählen · Enter öffnen · Strg+Enter im Spiel bzw. die Aufnahme · Esc schliesst':
        'Стрелки — выбор · Enter — открыть · Ctrl+Enter — в игре или в записи · Esc — закрыть',
    'Aktionen':
        'Действия',
    'Seiten':
        'Страницы',
    'Vorschlag von {ki}':
        'Предложено {ki}',
    'Enter':
        'Enter',
    'Strg+Enter':
        'Ctrl+Enter',
    '{ki} fragen: „{q}“':
        'Спросить {ki}: «{q}»',
    'Schickt nur die Frage und die Namen der Einstellungen an {ki}':
        'Отправляет {ki} только вопрос и названия настроек',
    '{ki} denkt nach …':
        '{ki} думает…',
    '{ki} hat nichts Passendes gefunden.':
        '{ki} не нашёл ничего подходящего.',
    '{ki} hat die Frage abgelehnt.':
        '{ki} отклонил вопрос.',
    '{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen.':
        '{ki}: ответ был обрезан – сформулируйте вопрос точнее и попробуйте ещё раз.',
    '{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen.':
        '{ki} сейчас перегружен – попробуйте ещё раз через несколько минут.',
    '{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht unterstützt.':
        '{ki} не принял запрос – он слишком большой или не поддерживается выбранной моделью.',
    'Annahmen':
        'Допущения',
    'Anzahl':
        'Количество',
    'Anzahl = {what}':
        'Количество = {what}',
    'Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).':
        'Убийца отнимает у генератора {lost} зарядов (событий регрессии: {events}).',
    'Diminishing Returns anwenden':
        'Учитывать убывающую отдачу',
    'Ein Generator, Survivor 1 allein':
        'Один генератор, выживший 1 в одиночку',
    'Ein Generator, {n} Survivor':
        'Один генератор, выживших: {n}',
    'Fünf Generatoren, alle zusammen':
        'Пять генераторов, все вместе',
    'Fünf Generatoren, jeder allein':
        'Пять генераторов, каждый отдельно',
    'Killer kommt bei':
        'Убийца приходит при',
    'Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).':
        'С убывающей отдачей: {on} · без неё: {off} (один генератор, все, без убийцы).',
    'Rechner':
        'Калькулятор',
    'Situation':
        'Ситуация',
    'Survivor {n}':
        'Выживший {n}',
    'S{n}: {v} c/s':
        'S{n}: {v} c/s',
    'Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}':
        'Проваленная проверка реакции стоит (доля генератора): {odds}',
    'Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}':
        'Отличная проверка реакции даёт (доля генератора, в среднем): {odds}',
    'Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}':
        'Каждая успешная проверка реакции даёт дополнительно (доля генератора, в среднем): {odds}',
    'Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}':
        'Шанс проверки реакции в секунду (с выбранными навыками): {odds}',
    'Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}':
        'Скорость на генераторе (зарядов в секунду, базовая 1): {speeds}',
    'Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach jedem Patch zu prüfen. Nicht berechnet: {names}.':
        'Значения из Dead by Daylight Wiki (deadbydaylight.wiki.gg, на {date}), проверять после каждого патча. Не учитываются: {names}.',
    'mit Killer':
        'с убийцей',
    'ohne Killer':
        'без убийцы',
    'verletzte, sterbende oder aufgehängte Survivor':
        'раненые, умирающие или повешенные выжившие',
    'Tokens (Haken an anderen als der Obsession)':
        'жетоны (повешения не одержимости)',
    'neu entzündete Totems':
        'вновь зажжённые тотемы',
    '1 = die Survivor sind im Terrorradius':
        '1 = выжившие в радиусе террора',
    'Kicks mit aktivem Perk (20 % statt 5 %)':
        'удары с активным перком (20 % вместо 5 %)',
    'Haken, die diesen Generator treffen':
        'повешения, бьющие по этому генератору',
    'Downs per Basisangriff in 32 m um diesen Generator':
        'сбивания обычной атакой в 32 м от этого генератора',
    'Downs, während dieser Generator markiert ist':
        'сбивания, пока этот генератор отмечен',
    'Einsätze auf diesen Generator':
        'применения на этом генераторе',
    'Tokens beim ersten Kick':
        'жетоны при первом ударе',
    'so oft wird dieser Generator blockiert':
        'сколько раз блокируется этот генератор',
    'erste Haken (1–3)':
        'первые повешения (1–3)',
    '1 = dieser Generator ist am Start blockiert':
        '1 = этот генератор заблокирован в начале',
    'An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. Aus: alle Boni zählen voll – zum Vergleich.':
        'Вкл. (как в игре с патча 9.6.0): из нескольких бонусов скорости наибольший учитывается полностью, второй — наполовину, третий — на четверть, четвёртый — на одну восьмую. Выкл.: все бонусы учитываются полностью — для сравнения.',
    'Eingerechnet: {what}.':
        'Учтено: {what}.',
    'Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln.':
        'Удары и количество для каждого перка убийцы считаются для каждого генератора отдельно.',
    '+{p} % Tempo':
        '+{p} % к скорости',
    '+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert':
        '+{p} % к скорости, если чинит ещё хотя бы один выживший',
    '+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort':
        '+{p} % к скорости за каждого другого выжившего у генератора (не более {max} %), для всех там',
    '+{p} % Tempo für alle am Generator; er regressiert halb so schnell':
        '+{p} % к скорости для всех у генератора; он регрессирует вдвое медленнее',
    '+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator':
        '+{p} % к скорости для всех на {s} с после совместно починенного генератора',
    'jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)':
        'каждая отличная проверка реакции подряд даёт на {p} % больше бонуса (до {n} жетонов)',
    'Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        'проверки реакции чаще: +{p} процентных пункта вероятности в секунду',
    'Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde':
        'проверки реакции чаще для всех у генератора: +{p} процентных пункта вероятности в секунду',
    'Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        'проверки реакции выживших чаще: +{p} процентных пункта вероятности в секунду',
    'ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr':
        'проваленная проверка реакции стоит выжившим на {p} % прогресса больше',
    'ein verfehlter Skill Check kostet {p} % Fortschritt mehr':
        'проваленная проверка реакции стоит на {p} % прогресса больше',
    'jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)':
        'каждая успешная проверка реакции других даёт в среднем +{p} % прогресса (d20)',
    'ein verfehlter Skill Check kostet {p} % weniger Fortschritt':
        'проваленная проверка реакции стоит на {p} % прогресса меньше',
    '+{p} Prozentpunkte Skill-Check-Chance je Token':
        '+{p} процентных пункта к шансу проверки реакции за жетон',
    'jeder Generator braucht {v} Ladungen weniger':
        'каждому генератору нужно на {v} зарядов меньше',
    'ein Generator braucht {v} Ladungen weniger':
        'одному генератору нужно на {v} зарядов меньше',
    '−{p} % Tempo je Anzahl (höchstens {max} %)':
        '−{p} % к скорости за каждую единицу (не более {max} %)',
    '−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)':
        '−{first} % к скорости за первый, −{p} % за каждый следующий (не более {max} %)',
    'ein Kick nimmt {total} % statt {base} %':
        'удар отнимает {total} % вместо {base} %',
    'ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %':
        'удар отнимает на {p} % больше; регрессия за {s} с растёт с {a} % до {b} %',
    'Regression mit {p} % für {s} s nach dem Kick':
        'регрессия {p} % в течение {s} с после удара',
    'Regression mit {p} %, solange niemand repariert':
        'регрессия {p} %, пока никто не чинит',
    'nimmt dem Generator sofort {p} %':
        'сразу отнимает у генератора {p} %',
    'der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token':
        'первый удар отнимает на {p} % больше за жетон и блокирует на {s} с за жетон',
    'blockiert den Generator {s} s':
        'блокирует генератор на {s} с',
    '{p} % bei {n}':
        '{p} % при {n}',
    '+{p} % Tempo, bis {n} Ladungen übertragen sind':
        '+{p} % к скорости, пока не передано {n} зарядов',
    'Noch kein Perk gewählt.':
        'Перки ещё не выбраны.',
    'Was die gewählten Perks tun':
        'Что делают выбранные перки',
    'Rechner zurücksetzen':
        'Сбросить калькулятор',
    'Leert alle Builds und setzt die Annahmen auf die Startwerte.':
        'Очищает все билды и возвращает допущения к исходным значениям.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.':
        'Раунды от баннера карты до конца раунда (от 1 мин), хранятся только локально.',
    ' für Survivor {n}':
        ' для выжившего {n}',
    'Andere heilen':
        'Лечение других',
    'Aufheben und Ablegen':
        'Поднять и бросить',
    'Aufhängen':
        'Повесить на крюк',
    'Aufschlüsselung':
        'Разбор по источникам',
    'Ausgangstor öffnen':
        'Открыть ворота',
    'Bedingung':
        'Условие',
    'Befreien':
        'Снять с крюка',
    'Bester nächster Perk':
        'Лучший следующий перк',
    'Bewegung (Haste, Hindered)':
        'Передвижение (Haste, Hindered)',
    'Build A':
        'Билд A',
    'Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt ist (− = jetzt schneller bzw. kürzer).':
        'Билд A запомнен: столбцы «Билд A» и «Разница» показывают его рядом с текущим выбором (− = сейчас быстрее или короче).',
    'Ducken':
        'Вприсядку',
    'Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder weitere am selben Generator kostet alle 15 % Tempo.':
        'Генератору нужно 90 зарядов, выживший даёт 1 в секунду; каждый следующий у того же генератора стоит всем 15 % скорости.',
    'Erholen am Boden (bis 95 %)':
        'Восстановление на земле (до 95 %)',
    'Fenster, langsam':
        'Окно, медленно',
    'Fenster, mittel':
        'Окно, средне',
    'Fenster, schnell':
        'Окно, быстро',
    'Fenster-Vault':
        'Перелезть через окно',
    'Gehen':
        'Шагом',
    'Generator beschädigen':
        'Повредить генератор',
    'Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – gerechnet wird wie bei Aktionen (Annahme).':
        'Скорость в м/с. Для Haste вместе с Hindered вики не даёт отдельной формулы – считается как для действий (допущение).',
    'Grundwert':
        'Базовое значение',
    'Haken (Befreien, Sabotieren)':
        'Крюки (снятие, саботаж)',
    'Haken sabotieren':
        'Саботировать крюк',
    'Heilen und Erholen':
        'Лечение и восстановление',
    'Hex-Totem segnen':
        'Благословить Hex-тотем',
    'Item':
        'Предмет',
    'Killer mit 3,85 m/s':
        'Убийца с 3,85 м/с',
    'Killer mit 4,4 m/s':
        'Убийца с 4,4 м/с',
    'Killer mit 4,6 m/s':
        'Убийца с 4,6 м/с',
    'Killer: Aktionen':
        'Убийца: действия',
    'Killer: Bewegung':
        'Убийца: передвижение',
    'Killer: Erholung nach Angriffen':
        'Убийца: восстановление после атак',
    'Kriechen':
        'Ползком',
    'Tokens des Perks':
        'жетоны перка',
    'Mit Diminishing Returns: {on} · ohne: {off} ({what}).':
        'С убывающей отдачей: {on} · без неё: {off} ({what}).',
    'Nach einem Fehlschlag':
        'После промаха',
    'Nach einem Treffer':
        'После попадания',
    'Nennwert':
        'Номинал',
    'Noch kein Perk gewählt, der in diesem Bereich wirkt.':
        'Ещё не выбран перк, действующий в этой области.',
    'Palette oder Wand zerstören':
        'Сломать доску или стену',
    'Palette, langsam':
        'Доска, медленно',
    'Palette, schnell':
        'Доска, быстро',
    'Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.':
        'Изображения перков: свои изображения (PNG или WebP, названные как перк) в папке «{folder}» папки данных появятся в списках после следующего запуска.',
    'Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen':
        'Комбинируйте перки и считайте, что они дают с убывающей отдачей',
    'Quelle':
        'Источник',
    'Rennen':
        'Бегом',
    'Reparieren (Generatoren)':
        'Починка (генераторы)',
    'Sich selbst heilen (Med-Kit)':
        'Самолечение (аптечка)',
    'Spind durchsuchen':
        'Обыскать шкафчик',
    'Sterbende aufheben':
        'Поднять умирающего',
    'Survivor im Team':
        'Выживших в команде',
    'Tempo {p} %':
        'скорость {p} %',
    'Tore mit Strom':
        'ворота запитаны',
    'Totem reinigen':
        'Очистить тотем',
    'Totem segnen':
        'Благословить тотем',
    'Totems, Truhen, Tore':
        'Тотемы, сундуки, ворота',
    'Tragen':
        'С ношей',
    'Truhe öffnen':
        'Открыть сундук',
    'Unterschied':
        'Разница',
    'Vaults (Fenster, Paletten)':
        'Перелезание (окна, доски)',
    'Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.':
        'Забывает билд A; таблица снова показывает только текущий выбор.',
    'Vergleich beenden':
        'Закончить сравнение',
    'Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch 9.6.0). Boni werden addiert, Mali multipliziert.':
        'Из нескольких бонусов (или штрафов) к одному и тому же наибольший считается полностью, второй – наполовину, третий – на 25 %, четвёртый – на 12,5 %, каждый следующий – на 5 % (с патча 9.6.0). Бонусы складываются, штрафы перемножаются.',
    'Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da.':
        'Время на действие; без базового значения в вики показана только скорость.',
    'alle':
        'все',
    'die Hälfte':
        'половина',
    'ein Generator, alle zusammen: {a} → {b}':
        'один генератор, все вместе: {a} → {b}',
    'eine':
        'один',
    'gesund':
        'здоров',
    'höchstens {p}':
        'не более {p}',
    'im Boon-Bereich':
        'в зоне Boon',
    'im Terrorradius':
        'в радиусе террора',
    'in Reichweite':
        'в радиусе действия',
    'mit der Obsession':
        'с одержимостью',
    'nach Auslösung':
        'после срабатывания',
    'nach einer Befreiung':
        'после снятия с крюка',
    'solange das Hex-Totem steht':
        'пока стоит Hex-тотем',
    'verletzt':
        'ранен',
    'wirkt mit':
        'действует',
    'zu {k}. am Generator: ×{c}':
        '{k} у генератора: ×{c}',
    'zählt zu':
        'учитывается',
    '{n} Hakenstufen':
        'стадий крюка: {n}',
    '{n} Survivor am Leben':
        'живых выживших: {n}',
    '{n} verletzt, sterbend oder am Haken':
        'ранены, умирают или на крюке: {n}',
    '{n} Tokens':
        'жетонов: {n}',
    '{side}: kein freier Platz im Build.':
        '{side}: в билде нет свободного места.',
    '{side}: kein weiterer Perk ändert hier etwas.':
        '{side}: ни один другой перк здесь ничего не меняет.',
    '{s} s lang':
        'на {s} с',
    'Tempo (relativ)':
        'Относительная скорость',
    '+{n} Ladungen im Werkzeugkasten':
        '+{n} зарядов в ящике с инструментами',
    '+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)':
        '+{p} % к скорости с ящиком с инструментами (улучшение: считается полностью)',
    'Add-on: 100 %':
        'улучшение: 100 %',
    'Add-ons':
        'Улучшения',
    'Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).':
        'Условные перки считаются активными (например, Resilience = ранен, Hope = ворота запитаны); условие указано в разборе. Ящик с инструментами действует при починке и саботаже, аптечка – при лечении; улучшения считаются полностью (без убывающей отдачи).',
    'Grundgeschwindigkeit':
        'Базовая скорость',
    'keine regulären Skill Checks, solange der Werkzeugkasten läuft':
        'нет обычных проверок реакции, пока работает ящик с инструментами',
    '+ {n} weitere':
        '+ ещё {n}',
    'Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Обновление заблокировано: OBS ведёт запись – перезапуск прервал бы её. Остановите запись и снова нажмите «Обновить и перезапустить».',
    'Ohne berechenbare Wirkung: {names}.':
        'Без рассчитываемого действия: {names}.',
    '1 = die Survivor leiden nach dem Heilen unter dem Effekt':
        '1 = выжившие под действием эффекта после лечения',
    'nur {name} zählt':
        'учитывается только {name}',
    'Tokens':
        'Жетоны',
    '{ki} hat unverständlich geantwortet.':
        'Ответ {ki} не удалось прочитать.',
    '{ki} ist nicht erreichbar – keine Internetverbindung?':
        '{ki} недоступен — нет подключения к интернету?',
    '{ki}: Zu viele Anfragen – gleich noch einmal versuchen.':
        '{ki}: слишком много запросов — повторите чуть позже.',
    'Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen.':
        'Нет ключа API — введите его в «Настройки → Подключения → {ki}».',
    'Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein Bild, kein Dateiname. Braucht einen eigenen API-Key.':
        'В большом редакторе клипов, «Ещё» › «ИИ и шаблоны»: вы пишете, что сделать с монтажом, {ki} предлагает шаги, вы применяете или отбрасываете их. Отправляются только ваше пожелание и монтаж в виде чисел — без изображения, без имени файла. Нужен свой ключ API.',
    '{ki}':
        '{ki}',
    'Im Clip-Editor {ki} nutzen':
        '{ki} в редакторе клипов',
    'z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short':
        'например, убрать первые 10 с, двойная скорость с 0:40, как Short',
    'Vorschlagen':
        'Предложить',
    'Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst.':
        'Отправляет {ki} ваше пожелание и монтаж в виде чисел (время, скорость, переходы — без изображения, без имени файла); ничего не меняется, пока вы не примените.',
    'Übernehmen':
        'Применить',
    'Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z).':
        'Выполняет предложенные шаги — отменяется одним шагом (Ctrl+Z).',
    'Verwerfen':
        'Отбросить',
    'Vergisst den Vorschlag; der Schnitt bleibt, wie er ist.':
        'Забывает предложение; монтаж остаётся как есть.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} nutzen“ einschalten und einen API-Key eintragen.':
        'Выкл. — включите «{ki} в редакторе клипов» в «Настройки → Подключения → {ki}» и введите ключ API.',
    'Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen.':
        'Монтаж тем временем изменился — запросите предложение заново.',
    '{ki} hat keinen passenden Schritt gefunden.':
        '{ki} не нашёл подходящего шага.',
    'Übernommen – Strg+Z macht es rückgängig.':
        'Применено — Ctrl+Z отменяет.',
    'übersprungen: {why}':
        'пропущено: {why}',
    'unbekannte Aktion':
        'неизвестное действие',
    'Zeiten fehlen':
        'нет времени',
    'Bereich zu kurz oder ausserhalb':
        'диапазон слишком короткий или вне клипа',
    'Tempo nicht erlaubt':
        'скорость недоступна',
    '{a}–{b} mit Tempo {f}×':
        '{a}–{b} со скоростью {f}×',
    'würde alles entfernen':
        'удалило бы всё',
    '{a}–{b} herausgeschnitten':
        '{a}–{b} вырезано',
    'nur {a}–{b} behalten':
        'оставлено только {a}–{b}',
    'Stelle ausserhalb':
        'момент вне клипа',
    'Schnitt bei {a}':
        'разрезано в {a}',
    'keine Änderung':
        'без изменений',
    'Blende ungültig':
        'переход недоступен',
    'Standbild: Dauer ungültig':
        'стоп-кадр: недопустимая длительность',
    'Untertitel zu kurz':
        'субтитр слишком короткий',
    '{n} weitere Schritte nicht ausgeführt (höchstens {max})':
        'ещё шагов не выполнено: {n} (не более {max})',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen.':
        'Сейчас невозможно — сначала завершите текущую правку, затем примените.',
    'Standbild bei {a} für {s} s':
        'стоп-кадр в {a} на {s} с',
    'Blende ohne Dauer':
        'переход без длительности',
    'Blenden: ein {i} s, aus {o} s':
        'переходы: появление {i} с, исчезание {o} с',
    'Export-Art unbekannt':
        'неизвестный тип экспорта',
    'Export-Art: {m}':
        'тип экспорта: {m}',
    'nur bei Export-Art Short':
        'только с типом экспорта Short',
    'Text fehlt':
        'нет текста',
    'Short-Titel „{t}“':
        'заголовок Short «{t}»',
    'Untertitel: Zeiten fehlen':
        'субтитр: нет времени',
    'zu viele Untertitel':
        'слишком много субтитров',
    'Untertitel {a}–{b}: „{t}“':
        'субтитр {a}–{b}: «{t}»',
    '{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der {ki_site} erlauben („API-Key holen“ öffnet sie).':
        '{ki}: у этого ключа API нет права читать список моделей («api.model.read») — разрешите это в {ki_site} («Получить ключ API» открывает её).',
    '{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen („API-Key holen“ öffnet sie).':
        '{ki}: этот ключ API не может отправлять запросы — проверьте его в {ki_site} («Получить ключ API» открывает её).',
    '{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen („API-Key holen“ öffnet die {ki_site}).':
        '{ki}: ключ API не принят — проверьте его в «Настройки → Подключения» («Получить ключ API» открывает {ki_site}).',
    '{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → „Guthaben aufladen“.':
        '{ki}: на API-аккаунте закончились средства — «Настройки → Подключения → Пополнить баланс».',
    'API-Key holen':
        'Получить ключ API',
    'Guthaben aufladen':
        'Пополнить баланс',
    'Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen Key anlegen und hier einfügen.':
        'Открывает страницу «API keys» в {ki_site} в браузере ({ki_site_host}). Создайте там ключ и вставьте его сюда.',
    'Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem {ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.':
        'Открывает страницу «Billing» в {ki_site} в браузере. API оплачивается заранее, отдельно от подписки {ki}; там же можно задать месячный лимит расходов.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. Braucht einen eigenen API-Key.':
        'Показывает строку «Спросить {ki}» в поиске (Ctrl+F). Только когда вы её выбираете, ваш вопрос и названия настроек, страниц и действий отправляются {ki} ({ki_host}) — никогда не раунды, карты или данные игры. Нужен свой ключ API.',
    'Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet einen kleinen Betrag deines API-Guthabens).':
        'Отправляет {ki} маленький тестовый вопрос и сообщает, принят ли ключ API (стоит немного средств с вашего баланса API).',
    'Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.':
        'Удаляет ключ API с этого ПК; после этого поиск больше не спрашивает {ki}.',
    'In der Suche {ki} fragen können':
        'Разрешить поиску спрашивать {ki}',
    'API-Key':
        'Ключ API',
    'Key prüfen':
        'Проверить ключ',
    'Key löschen':
        'Удалить ключ',
    '{ki}: Key funktioniert.':
        '{ki}: ключ работает.',
    '{ki}: prüfe den Key …':
        '{ki}: проверка ключа…',
    '{ki}: kein API-Key eingetragen.':
        '{ki}: ключ API не введён.',
    '{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).':
        '{ki}: это не похоже на ключ API (он начинается с {ki_prefix}).',
    '{ki}: Key eingetragen.':
        '{ki}: ключ введён.',
    'Einrichtung':
        'Настройка',
    'Optional':
        'Необязательно',
    '{n} von {total} angesehen':
        'Просмотрено {n} из {total}',
    'Killer – am häufigsten':
        'Убийцы – чаще всего',
    'Runden dieser Auswahl':
        'Раунды этой выборки',
    'Alle Runden der Auswahl':
        'Все раунды выборки',
    'Weitere Auswertungen':
        'Другие разделы',
    'Region: {name}':
        'Регион: {name}',
    'Killer: {name}':
        'Убийца: {name}',
    'Map: {name}':
        'Карта: {name}',
    'Modus: {name}':
        'Режим: {name}',
    'Ohne Farming':
        'Без фарма',
    'Diesen Filter entfernen – die Statistik zeigt dann wieder alle.':
        'Убрать этот фильтр – статистика снова покажет всё.',
    'Zurück zur Übersicht der Statistik.':
        'Назад к обзору статистики.',
    'Öffnet „{name}“ mit allen Zahlen dazu.':
        'Открывает «{name}» со всеми цифрами.',
    'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.':
        'Открывает полный список раундов этой выборки – там их можно исправить, удалить и экспортировать.',
    'Favoriten':
        'Избранное',
    'Favorit':
        'В избранное',
    'Favorit an/aus':
        'Избранное вкл./выкл.',
    'Realm …':
        'Мир …',
    'Nur die Maps eines Realms zeigen.':
        'Показывать карты только одного мира.',
    'Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese.':
        'Отмечает карту как избранную – «Избранное» вверху показывает только их.',
    'Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder Rechtsklick auf eine Kachel.':
        'Избранного пока нет. Нажмите на карту и справа «В избранное» – или правый щелчок по плитке.',
    'Nur Fehler':
        'Только ошибки',
    'Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.':
        'Показать все строки. Число – сколько их в журнале.',
    'Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen dieser Art das Log hält.':
        'Показать только этот вид – ещё один щелчок добавляет или убирает его. Число – сколько строк этого вида в журнале.',
    'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.':
        'Показывает только ошибки – чтобы быстро увидеть, что пошло не так.',
    'schnellste':
        'быстрее всех',
    'Schritt {n} von {total}':
        'Шаг {n} из {total}',
    'Sprache':
        'Язык',
    'Sprache dieses Programms:':
        'Язык этой программы:',
    'Weiter':
        'Далее',
    'Zurück':
        'Назад',
    'Überspringen':
        'Пропустить',
    'Einrichtung: {step}':
        'Настройка: {step}',
    'Aufgeteilt':
        'Подробно',
    'CPU-Temperatur':
        'Температура CPU',
    'GPU gedrosselt':
        'Троттлинг GPU',
    'GPU-Leistung':
        'Мощность GPU',
    'GPU-Speicher':
        'Память GPU',
    'GPU-Temperatur':
        'Температура GPU',
    'Hotspot':
        'Хотспот',
    'Höchstwert':
        'Максимум',
    'Höchstwerte':
        'Максимальные значения',
    'RAM':
        'RAM',
    'Runden, zusammen {time}':
        'раунды, всего {time}',
    'VRAM':
        'VRAM',
    'Wert':
        'Значение',
    '{n} von {total}':
        '{n} из {total}',
    'Ø CPU-Temperatur':
        'Ср. температура CPU',
    'Ø GPU-Last':
        'Ср. нагрузка GPU',
    'Ø GPU-Leistung':
        'Ср. мощность GPU',
    'Ø GPU-Temperatur':
        'Ср. температура GPU',
    'über {n} Runden':
        'по раундам: {n}',
    'Bilanz: Ø 2,8 Kills · 12 Runden':
        'Итоги: ср. 2,8 убийства · 12 раундов',
    'Infos und Schrift (Name, Timer, Bilanz, Server)':
        'Сведения и текст (название, таймер, итоги, сервер)',
    'Eigenes Element unter der Karte':
        'Отдельный элемент под картой',
    'Eigenes Element über der Karte':
        'Отдельный элемент над картой',
    'Eigenes Element, eigene Position':
        'Отдельный элемент, своя позиция',
    'Mit der Karte verbunden, unten':
        'Вместе с картой, снизу',
    'Mit der Karte verbunden, oben':
        'Вместе с картой, сверху',
    'Infos':
        'Сведения',
    'INFOS':
        'СВЕДЕНИЯ',
    'In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine Sofort-Clips (F8) und keinen Vorlauf.':
        'Буфер повтора OBS не включён — OBS: Настройки → Вывод → Буфер повтора → «Включить буфер повтора» и применить. Без него нет мгновенных клипов (F8) и предзаписи.',
    'Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)':
        'Буфер повтора в OBS не включён (Настройки → Вывод → Буфер повтора)',
    'Karten im selben Balken gleich breit':
        'Карточки в одной полосе одной ширины',
    'Zu einer Spalte zusammenführen':
        'Объединить в один столбец',
    'Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – untereinander ergeben sie eine Spalte mit bündigen Rändern.':
        'Карточки в одной чёрной полосе рисуются шириной с самую широкую из них — друг под другом они образуют столбец с ровными краями.',
    'Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der Systemwerte. Rückgängig mit Strg+Z.':
        '«Сегодня» под системными данными, музыка под «Сегодня», всё одной ширины — один столбец в полосе системных данных. Отмена — Ctrl+Z.',
    'Cover':
        'Обложка',
    'Wie der Stil':
        'Как у стиля',
    'Rund':
        'Круглая',
    'Eckig':
        'Квадратная',
    '{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr (der schwarze Balken ist voll).':
        '{what} здесь уже максимального размера — с {cap} % ползунок ничего не меняет (чёрная полоса заполнена).',
    'Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).':
        'Больше — с «Карта может быть больше полосы» (тогда она заходит на картинку игры).',
    'Spielbild':
        'Картинка игры',
    'Map-Name':
        'Название карты',
    'Gold (Standard)':
        'Золото (по умолчанию)',
    'Blutrot':
        'Кроваво-красная',
    'Eisblau':
        'Ледяная синяя',
    'Giftgrün':
        'Ядовито-зелёная',
    'Lila':
        'Фиолетовая',
    '„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit':
        '«Сегодня»: раунды, время игры, ср. убийства/побеги, часы',
    'Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den Grössenregler („Heute“ wählen).':
        'Отдельная карточка, пока в матче на экране карта: сколько раундов вы сыграли сегодня, как долго, ср. убийства или побеги со страницы статистики и время суток. Позиция — ниже, размер — ползунком размера (выберите «Сегодня»).',
    'Dunkle Fläche hinter „Heute“':
        'Тёмный фон за «Сегодня»',
    'Vorlage':
        'Шаблон',
    # 1.57.42: own presets
    'Eigene Vorlagen':
        'Свои шаблоны',
    'Eigene: {name}':
        'Свой: {name}',
    'Gib zuerst einen Namen für die Vorlage ein.':
        'Сначала введите имя шаблона.',
    'Speichert Position und Grösse aller Elemente unter diesem Namen – danach oben unter „Vorlage“ wählbar.':
        'Сохраняет положение и размер всех элементов под этим именем – затем его можно выбрать вверху в «Шаблон».',
    'Wähle oben unter „Vorlage“ eine eigene Vorlage aus.':
        'Выберите вверху в «Шаблон» один из своих шаблонов.',
    'Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).':
        'Удаляет свой шаблон, выбранный вверху в «Шаблон» (или с введённым именем).',
    'Eigene Vorlage löschen':
        'Удалить свой шаблон',
    'Vorlage anwenden':
        'Применить шаблон',
    'Alles links':
        'Всё слева',
    'Alles rechts':
        'Всё справа',
    'Verteilt: Karte links, Werte rechts':
        'Раздельно: карта слева, данные справа',
    'Vorlage „{name}“ angewendet.':
        'Шаблон «{name}» применён.',
    'Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt die vorherige zurück.':
        'Сразу расставляет карту, системные данные, «Сегодня» и музыку по выбранной схеме. «Отменить» возвращает предыдущую.',
    'Weich ein- und ausblenden':
        'Плавное появление и исчезание',
    'In kleinen DBD-Fenstern ausblenden':
        'Скрывать в маленьких окнах DBD',
    'Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und aufgenommen.':
        'Маленькое окно DBD ({w}×{h}) — оверлей скрыт, раунды по-прежнему считаются и записываются.',
    'Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Обновление заблокировано: идёт раунд. После окончания раунда снова нажмите «Обновить и перезапустить».',
    'Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby war schon voll.':
        'Все фарм-раунды выборки, даже при «Скрыть фарм». Определено неверно? Измените в «Последние раунды». Ожидание «сразу»: лобби уже было полным.',
    'Keine Farming-Runden in dieser Auswahl.':
        'В этой выборке нет фарм-раундов.',
    '{n} als Killer · {m} als Survivor':
        'за убийцу: {n} · за выжившего: {m}',
    'Spielzeit':
        'Время игры',
    'vom Map-Banner bis zum Rundenende':
        'от баннера карты до конца раунда',
    'BP':
        'BP',
    '{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.':
        'У сохранённых матчей ({n}) есть снаряжение, но ни один из них не входит в эту выборку. Свои игры учитываются только с фильтром роли «Свои игры», фарм-раунды — не со «Скрыть фарм», матчи короче минуты, до первого раунда Fog Scout и удалённые — вообще нет.',
    'DBD-Fenster wieder gross genug – Overlay wieder an.':
        'Окно DBD снова достаточно большое — оверлей снова включён.',
    'Overlay anzeigen':
        'Показывать оверлей',
    'Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.':
        'Главный переключатель: выкл. = программа ничего не показывает в игре (карта, системные данные, «Сегодня», музыка). Распознавание, статистика и записи продолжаются. Также кнопка на странице «Обзор».',
    'Overlay eingeschaltet.':
        'Оверлей включён.',
    'Overlay ausgeschaltet – die Erkennung läuft weiter.':
        'Оверлей выключен — распознавание продолжается.',
    'Overlay ausschalten':
        'Выключить оверлей',
    'Overlay einschalten':
        'Включить оверлей',
    'Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die Erkennung, Statistik und Aufnahmen laufen weiter.':
        'Скрывает всё, что программа показывает в игре — карту, системные данные, «Сегодня», музыку. Распознавание, статистика и записи продолжаются.',
    'Zeigt das Overlay im Spiel wieder an.':
        'Снова показывает оверлей в игре.',
    'Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. Die Musik hat ihr eigenes Häkchen.':
        'Карта, системные данные и «Сегодня» появляются и исчезают за треть секунды, а не выскакивают. У музыки свой флажок.',
    'Unter „Heute“':
        'Под «Сегодня»',
    'Unter der Musik':
        'Под музыкой',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.':
        'Полупрозрачный тёмный фон со скруглёнными углами за «Сегодня».',
    'HEUTE':
        'СЕГОДНЯ',
    'ENTKOMMEN ':
        'ПОБЕГИ ',
    'HEUTE ':
        'СЕГОДНЯ ',
    'UHR ':
        'ВРЕМЯ ',
    '{n} RUNDEN · {time}':
        'РАУНДЫ: {n} · {time}',
    'Ø KILLS ':
        'СР. УБИЙСТВА ',
    'NORMAL ':
        'ОБЫЧНЫЕ ',
    'FARMING ':
        'ФАРМ ',
    'BP/H ':
        'BP/Ч ',
    'OLED-Schwarz':
        'OLED-чёрный',
    'Hintergründe fast schwarz statt dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder Akzentfarbe. Im hellen Modus ohne Wirkung.':
        'Фоны почти чёрные вместо тёмно-серых — подходит для OLED-экранов и сочетается с любым акцентным цветом. В светлом режиме не действует.',
    'Eigene Farbe':
        'Свой цвет',
    'Eigene Farbe …':
        'Свой цвет…',
    'Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar ist.':
        'Выберите любой цвет — программа подстроит его яркость, чтобы всё читалось.',
    '„Läuft gerade“: Titel, Interpret und Cover':
        '«Сейчас играет»: название, исполнитель и обложка',
    'Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.':
        'Читает название и исполнителя из медиаэлементов Windows (тот же список, что во всплывающем окне громкости Windows) — только показ, программа ничем не управляет и ничего не сохраняет.',
    'Unter den Systemwerten':
        'Под системными данными',
    'Rechts unten im Balken':
        'Внизу справа в полосе',
    'Links unten im Balken':
        'Внизу слева в полосе',
    'MUSIK':
        'МУЗЫКА',
    'läuft gerade':
        'сейчас играет',
    'Albumcover zeigen':
        'Показывать обложку альбома',
    'Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik':
        'Показывать и видео (YouTube, Twitch…) — выкл.: только музыка',
    'Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, ein Video nicht.':
        'Медиаэлементы сообщают и о видео в браузере. Вкл.: видео показывается как «▶ Название» с каналом ниже. Выкл.: карточка показывает только музыку. Различаются по альбому: музыкальные сервисы его сообщают, видео — нет.',
    'Balken in der Farbe des Covers':
        'Полоса цвета обложки',
    'Dunkle Fläche hinter Karte und Infos':
        'Тёмный фон за картой и её строками',
    'Dunkle Fläche hinter den Systemwerten':
        'Тёмный фон за системными данными',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter „Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.':
        'Полупрозрачный тёмный фон со скруглёнными углами за картой, таймером и строками сведений (и за «Ожидание карты») — легко читать поверх ярких мест игры.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.':
        'Полупрозрачный тёмный фон со скруглёнными углами за системными данными и «Сегодня».',
    'Restzeit statt Länge (−1:46)':
        'Оставшееся время вместо длительности (−1:46)',
    'Dunkle Fläche hinter der Musikkarte':
        'Тёмный фон за музыкальной карточкой',
    'Weich ein- und ausblenden (auch beim nächsten Lied)':
        'Плавное появление и исчезание (и при следующей песне)',
    'Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.':
        'Полоса прогресса принимает основной цвет обложки альбома, как в Spotify. Серые обложки — белый.',
    'Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.':
        'Справа от полосы: сколько ещё играет песня, вместо её общей длительности.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die Karte über hellen Stellen im Spiel liegt.':
        'Полупрозрачный тёмный фон со скруглёнными углами за обложкой и текстом — легко читать, когда карточка лежит поверх ярких мест игры.',
    'Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein neues Lied beginnt.':
        'Музыкальная карточка появляется и исчезает за треть секунды, а не выскакивает — и когда начинается новая песня.',
    'Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.':
        'Изображение песни слева от названия и исполнителя — его предоставляет Windows; оно хранится только в памяти.',
    'Gross – Cover oben, Titel darunter':
        'Большая — обложка сверху, название под ней',
    'Kompakt – Cover links':
        'Компактная — обложка слева',
    'Fortschritt des Lieds zeigen':
        'Показывать прогресс песни',
    'Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.':
        'Под названием и исполнителем: насколько проиграна песня, с полосой и длительностью — как в Spotify.',
    'KARTE · Strg+Mausrad = Grösse':
        'КАРТА · Ctrl+колесо = размер',
    'Ziehst: {name}':
        'Перетаскивание: {name}',
    'Unter der Maus: {name}':
        'Под мышью: {name}',
    'Kartenstil':
        'Стиль карты',
    'Kartenstil: {style}.':
        'Стиль карты: {style}.',
    'Map wählen …':
        'Выбрать карту…',
    'Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten Match übernimmt die automatische Erkennung wieder.':
        'На страницу «Карты»: показать карту вручную (двойной щелчок или «Показать»). Со следующего матча снова работает автоматическое распознавание.',
    'Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über „Map wählen“.':
        'Появляется сама, как только в матче появляется баннер карты — или вручную через «Выбрать карту».',
    'Wann zeigen':
        'Когда показывать',
    'Alle Maps':
        'Все карты',
    'Zuletzt gespielt':
        'Последние сыгранные',
    'Suchen: Name, Realm, Abkürzung …':
        'Поиск: название, мир, сокращение…',
    'Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die Erkennung übernimmt beim nächsten Match wieder.':
        'Щелчок или Enter = посмотреть крупно · двойной щелчок или Ctrl+Enter = показать сейчас. Со следующего матча снова работает распознавание.',
    'Zurück zu den Karten des Realms (Esc).':
        'Назад к картам мира (Esc).',
    'Allgemein':
        'Общие',
    'Alle Einstellungen zurücksetzen':
        'Сбросить все настройки',
    'Alle Einstellungen zurückgesetzt.':
        'Все настройки сброшены.',
    'Standard wiederherstellen':
        'Вернуть по умолчанию',
    'Ausschalten':
        'Выключить',
    '{free} von {total} Regionen freigegeben':
        'Разрешено регионов: {free} из {total}',
    'DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.':
        'DBD запущена — изменение вступит в силу только после перезапуска DBD.',
    'Suchen …':
        'Поиск…',
    'Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, Server-Auswahl im Programm …). Runden, Match-Daten und eigene Bilder bleiben; das Programm startet danach neu. Vorher sichern: „Einstellungen exportieren“.':
        'Возвращает все настройки к исходному состоянию (оверлей, горячие клавиши, распознавание, выбор регионов в программе…). Раунды, данные матчей и свои изображения сохраняются; программа затем перезапускается. Сначала сделайте копию: «Экспорт настроек».',
    'Grösse {pct} %':
        'размер {pct} %',
    'Eigene Einstellungen dieser Map: {what}':
        'Свои настройки этой карты: {what}',
    'Eigene Grösse und Drehung zurücksetzen':
        'Сбросить свой размер и поворот',
    'Kartenbild ersetzen …':
        'Заменить изображение карты…',
    'Im schwarzen Rand, solange die Karte im Match zu sehen ist. Das meiste kommt von Windows und vom NVIDIA-Treiber. CPU-Temperatur, CPU-Leistung, Hotspot und FPS misst nur HWiNFO („Shared Memory Support“ an). Fehlt ein Wert, fehlt auch sein Feld. FPS zeigen auch Steam und die Xbox Game Bar, ohne HWiNFO.':
        'В чёрной полосе, пока в матче на экране карта. Большая часть данных — от Windows и драйвера NVIDIA. Температуру CPU, мощность CPU, hotspot и FPS измеряет только HWiNFO (включена «Shared Memory Support»). Если значения нет, нет и его поля. FPS показывают также Steam и Xbox Game Bar, без HWiNFO.',
    'Stärkster CPU-Kern (Last)':
        'Самое загруженное ядро CPU (нагрузка)',
    'CPU-Leistung in Watt (HWiNFO)':
        'Мощность CPU в ваттах (HWiNFO)',
    'In jeder Darstellung':
        'В любом виде',
    'KERN MAX':
        'ЯДРО МАКС',
    '{n} % Leistung':
        '{n} % мощности',
    'Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.':
        'Ядро процессора с наибольшей нагрузкой. DBD использует лишь несколько ядер: одно может быть загружено полностью, хотя общая нагрузка CPU кажется низкой. Из HWiNFO, иначе из Windows. Действует для любого вида. По умолчанию выключено.',
    'Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.':
        'Сколько процессор потребляет сейчас, только с HWiNFO. Действует для любого вида. По умолчанию выключено.',
    'Standard (wie ausgeliefert)':
        'Стандарт (как в поставке)',
    'Fenster {size}':
        'окно {size}',
    'alle Fenstergrössen':
        'все размеры окна',
    'Gilt für: {window}':
        'Действует для: {window}',
    'Gilt für: {maps} · {window}':
        'Действует для: {maps} · {window}',
    'nur {map}':
        'только {map}',
    'alle Maps (keine Map eingeblendet)':
        'все карты (карта не показана)',
    'Letzte 7 Tage':
        'Последние 7 дней',
    'Letzte 30 Tage':
        'Последние 30 дней',
    'Rolle/Killer':
        'Роль/убийца',
    'Weitere 100 Runden anzeigen':
        'Показать ещё 100 раундов',
    'Runden exportieren':
        'Экспорт раундов',
    '{n} Runden exportiert: {path}':
        'Экспортировано раундов: {n} — {path}',
    'Median':
        'Медиана',
    '{n} Runden':
        'Раунды: {n}',
    'Längste':
        'Самое долгое',
    'Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 ältere an.':
        'Список показывает 100 самых новых раундов выборки; каждый щелчок добавляет ещё 100 более старых.',
    'Server-Tab öffnen':
        'Открыть вкладку «Сервер»',
    'Match-Daten einrichten …':
        'Настроить данные матчей…',
    'Einrichten …':
        'Настроить…',
    'Noch keine Runden heute':
        'Сегодня раундов ещё нет',
    'Stats-Seite':
        'Страница статистики',
    'nicht eingerichtet':
        'не настроено',
    'Match-Daten':
        'Данные матчей',
    'Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, danach zählen Kills, Entkommen und Bloodpoints in der Statistik.':
        'В «Настройки → Данные матчей → Официальные данные матчей»: один раз установите юзерскрипт в браузер, и убийства, побеги и очки крови будут учитываться в статистике.',
    'CPU DROSSELT (TEMP.)':
        'ТРОТТЛИНГ CPU (ТЕМП.)',
    'CPU gedr.':
        'Тротт. CPU',
    'GPU gedr.':
        'Тротт. GPU',
    'CPU gedrosselt':
        'Троттлинг CPU',
    'CPU Ø W':
        'CPU ср. Вт',
    'CPU-Leistung':
        'Мощность CPU',
    'Kern Ø %':
        'Ядро ср. %',
    'Ø CPU-Leistung':
        'Ср. мощность CPU',
    'Ø stärkster CPU-Kern':
        'Ср. самое загруженное ядро CPU',
    'Niedrigstes FPS-Tief':
        'Наименьший мин. FPS',
    'Ø FPS':
        'Ср. FPS',
    'Ø FPS-Tief':
        'Ср. мин. FPS',
    'FPS Ø':
        'FPS ср.',
    'FPS Tief':
        'Мин. FPS',
    'Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden':
        'Щелчок: сортировка · правый щелчок: показать/скрыть столбцы',
    'Alle Spalten zeigen':
        'Показать все столбцы',
    'Exportieren …':
        'Экспорт…',
    'Zeitraum':
        'Период',
    'Von':
        'С',
    'Bis':
        'По',
    'TT.MM.JJJJ HH:MM – auch nur ein Datum (ganzer Tag) oder nur eine Uhrzeit (heute); leer = offen.':
        'ДД.ММ.ГГГГ ЧЧ:ММ — подойдёт и только дата (весь день) или только время (сегодня); пусто = без ограничения.',
    'Gestern':
        'Вчера',
    'Alles':
        'Всё',
    'Eigener Zeitraum':
        'Свой период',
    'Filter':
        'Фильтры',
    'Custom Games einschliessen':
        'Включать свои игры',
    'Farming-Runden einschliessen':
        'Включать фарм-раунды',
    'Spalten':
        'Столбцы',
    'Start':
        'Начало',
    'Realm':
        'Мир',
    'Ping (ms)':
        'Пинг (мс)',
    'Kills':
        'Убийства',
    'Normal':
        'Обычный',
    'ja':
        'да',
    'nein':
        'нет',
    'CSV-Datei (Excel)':
        'CSV-файл (Excel)',
    'Textliste (eine Zeile je Runde)':
        'Текстовый список (строка на раунд)',
    '{n} Runden, {m} Spalten':
        'Раунды: {n}, столбцы: {m}',
    'Zeitangabe nicht lesbar: „{text}“ – Format TT.MM.JJJJ HH:MM.':
        'Не удаётся прочитать время «{text}» — формат ДД.ММ.ГГГГ ЧЧ:ММ.',
    'Nichts zu kopieren – keine Runde passt, oder keine Spalte gewählt.':
        'Нечего копировать — нет подходящих раундов или не выбран ни один столбец.',
    'Nichts zu speichern – keine Runde passt, oder keine Spalte gewählt.':
        'Нечего сохранять — нет подходящих раундов или не выбран ни один столбец.',
    'In Zwischenablage kopieren':
        'Копировать в буфер обмена',
    'Als Datei speichern …':
        'Сохранить в файл…',
    'Schliessen':
        'Закрыть',
    '{n} Runden in die Zwischenablage kopiert.':
        'Скопировано в буфер обмена раундов: {n}.',
    'Spalte „{name}“ mit ausgeben.':
        'Включить столбец «{name}».',
    'Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl – als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind vorbelegt.':
        'Открывает окно экспорта: период (в том числе с–по), роль, убийца, карта, регион, столбцы на выбор — как CSV для Excel или как текстовый список в буфер обмена. Фильтры статистики подставлены заранее.',
    'Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – zum Einfügen in Discord, Excel oder einen Editor.':
        'Копирует раунды в выбранном виде (CSV или текстовый список) в буфер обмена — чтобы вставить в Discord, Excel или редактор.',
    'Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) oder Textliste (.txt).':
        'Сохраняет раунды в файл: CSV (точка с запятой, UTF-8 с BOM — Excel открывает напрямую) или текстовый список (.txt).',
    'Schliesst das Fenster.':
        'Закрывает окно.',
    'Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.':
        'Выкл.: свои игры (свои лобби, боты) не включаются.',
    'Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.':
        'Выкл.: фарм-раунды (кроссплей выключен или регион фарма) не включаются.',
    'Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.':
        'Строка на раунд, столбцы через точку с запятой, со строкой заголовка.',
    'Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – zum Einfügen in einen Chat.':
        'Строка на раунд, выбранные столбцы через « · », без заголовка — чтобы вставить в чат.',
    'Verbindungen':
        'Подключения',
    'Ton':
        'Звук',
    'Aufräumen':
        'Очистка',
    'Port':
        'Порт',
    'Passwort':
        'Пароль',
    'Verbindung testen':
        'Проверить подключение',
    'Aufnahmeordner wählen …':
        'Выбрать папку записей…',
    '(kein Ordner gewählt)':
        '(папка не выбрана)',
    'Platz für Aufnahmen':
        'Место для записей',
    'Ganze Platte (Älteste weg, wenn sie voll wird)':
        'Весь диск (старые удаляются при заполнении)',
    'Vorlauf aus dem OBS-Wiederholungspuffer sichern':
        'Сохранять предзапись из буфера повтора OBS',
    'Ordner für die Aufnahmen (z. B. auf der externen Platte)':
        'Папка для записей (например, на внешнем диске)',
    'Aufnahmeordner: {path}':
        'Папка записей: {path}',
    'Verbinde mit OBS …':
        'Подключение к OBS…',
    'Aufnahme: {text}':
        'Запись: {text}',
    'Aufnahme gespeichert: {file}':
        'Запись сохранена: {file}',
    'Aufnahmen gelöscht (Platz): {n}':
        'Удалено записей (место): {n}',
    'OBS hat die Verbindung geschlossen':
        'OBS закрыл соединение',
    'OBS antwortet nicht auf die Anfrage {kind}':
        'OBS не отвечает на запрос {kind}',
    'OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})':
        'OBS недоступен — запущен ли OBS с включённым сервером WebSocket? ({error})',
    'Keine Antwort von obs-websocket':
        'Нет ответа от obs-websocket',
    'Kein obs-websocket auf diesem Port':
        'На этом порту нет obs-websocket',
    'Falsche WebSocket-Antwort':
        'Неверный ответ WebSocket',
    'Unerwartete Begrüssung von OBS':
        'Неожиданное приветствие от OBS',
    'Unerwartete Antwort von OBS':
        'Неожиданный ответ от OBS',
    'OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)':
        'OBS требует пароль (OBS: Сервис → Настройки сервера WebSocket)',
    'OBS hat die Anmeldung abgelehnt – Passwort falsch?':
        'OBS отклонил вход — неверный пароль?',
    'OBS {version} verbunden':
        'OBS {version} подключён',
    'nimmt gerade auf':
        'идёт запись',
    'bereit':
        'готов',
    'Wiederholungspuffer läuft':
        'буфер повтора работает',
    'Wiederholungspuffer aus (kein Vorlauf)':
        'буфер повтора выключен (без предзаписи)',
    'Ordner: {folder}':
        'Папка: {folder}',
    'Ordner/Laufwerk nicht gefunden':
        'папка/диск не найдены',
    'Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen':
        'Диск для записей почти заполнен — раунд не записывается',
    'OBS nimmt schon auf (von Hand?) – nichts gestartet':
        'OBS уже записывает (вручную?) — ничего не запущено',
    'Nimmt die Runde auf':
        'Запись раунда',
    "Aufnahme liegt in OBS' eigenem Ordner: {path}":
        'Запись в собственной папке OBS: {path}',
    'Gespeichert: {file}':
        'Сохранено: {file}',
    'Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.':
        'Программа запускает запись OBS при баннере карты и останавливает её при распознанном конце раунда (obs-websocket, только на этом ПК). OBS должен быть запущен.',
    'Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer und ob der Aufnahmeordner erreichbar ist.':
        'Один раз подключается к OBS и показывает его версию, идёт ли запись, буфер повтора и доступна ли папка записей.',
    'Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.':
        'Если буфер повтора OBS работает, он сохраняется при баннере карты — тогда начало (появление) не теряется, но файл содержит и лобби, и экран загрузки. По умолчанию выключено с версии 1.5.5 (пожелание пользователя: только раунд). Файл лежит рядом с раундом как «(Vorlauf)».',
    'Wiederholungspuffer mit DBD starten und stoppen':
        'Запускать и останавливать буфер повтора вместе с DBD',
    'Nur das DBD-Fenster aufnehmen':
        'Записывать только окно DBD',
    'Bildquelle {name} über {over} gelegt':
        'Источник изображения {name} размещён над {over}',
    'Bildquelle angelegt: {name} (Szene „{scene}“)':
        'Источник изображения создан: {name} (сцена «{scene}»)',
    'Bildquelle in der Szene „{scene}“ ausgeblendet: {name}':
        'Источник изображения скрыт в сцене «{scene}»: {name}',
    'Bildquelle zur Szene „{scene}“ hinzugefügt: {name}':
        'Источник изображения добавлен в сцену «{scene}»: {name}',
    'Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        'Источник изображения снова показан в сцене «{scene}»: {name}',
    'Bildquelle {name} zeigt jetzt {exe}':
        'Источник изображения {name} теперь показывает {exe}',
    'DBD-Fenster in OBS nicht eingerichtet: {error}':
        'Окно DBD не настроено в OBS: {error}',
    'OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin keine Sofort-Clips (F8) und kein Vorlauf.':
        'OBS не смог запустить буфер повтора (OBS сообщает об ошибке вывода, чаще всего кодировщика — подробности в журнале OBS). Программа повторит попытку только при следующем запуске DBD; до тех пор нет мгновенных клипов (F8) и предзаписи.',
    "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows auf. Aus: die Quelle wird nur ausgeblendet, deine eigene Bildschirmaufnahme bleibt unangetastet.":
        "Программа создаёт в OBS захват окна «Fog Scout – DBD-Fenster» (поверх транслируемой сцены, вписанный в холст) и переключает его на Steam, Epic или Store. Тогда записывается только игра — без Discord, уведомлений и без оверлея этой программы. OBS захватывает здесь через Windows. Выкл.: источник только скрывается, ваш собственный захват экрана остаётся нетронутым.",
    'Das Programm startet den Wiederholungspuffer in OBS, sobald DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er ausserhalb des Spiels nichts und du musst nicht daran denken.':
        'Программа запускает буфер повтора OBS, как только запускается DBD, и останавливает его, когда DBD закрывается — так он ничего не стоит вне игры, и о нём не нужно помнить.',
    'Nachlauf nach dem Rundenende':
        'Хвост после конца раунда',
    'Overlay mit in die Aufnahme':
        'Оверлей в запись',
    'Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.':
        'Захват окна не содержит оверлей этой программы (это её собственные окна). Если флажок стоит, программа записывает видимый оверлей — карту, строки, системные данные, «Сегодня», музыку — как изображение в свою папку кэша и создаёт на его основе в OBS источник изображения «Fog Scout – Overlay» точно там, где оверлей лежит над окном DBD. Только вместе с «Записывать только окно DBD»; захват экрана и так показывает оверлей. Выкл.: источник только скрывается.',
    'Overlay in OBS nicht eingerichtet: {error}':
        'Оверлей не настроен в OBS: {error}',
    '{n} s':
        '{n} с',
    'keiner':
        'нет',
    'Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.':
        'Диск для записей не подключён — раунды не записываются.',
    'OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})':
        'OBS не запущен — раунды не записываются. ({error})',
    'OBS bereit – Runden werden aufgenommen':
        'OBS готов — раунды записываются',
    'Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).':
        'Запись выглядит повреждённой ({why}): {file} — проверьте настройки OBS (кодировщик, диск).',
    'Aufnahme':
        'Запись',
    'Vorlauf und Runde zu einer Datei zusammenfügen':
        'Склеивать предзапись и раунд в один файл',
    'Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme – ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.':
        'После раунда ffmpeg ставит предзапись перед записью — без перекодирования, секунды работы. По умолчанию выключено с версии 1.5.5: на ПК пользователя часть раунда в склеенном файле проигрывалась слишком быстро. Если не получится, остаются оба файла.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; bis dahin bleibt der Vorlauf eine eigene Datei.':
        'Нет ffmpeg (пакет imageio-ffmpeg) — start.bat установит его при следующем запуске; до тех пор предзапись остаётся отдельным файлом.',
    'Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben':
        'Сохранено: {file} — предзапись не склеена, лежит рядом отдельным файлом',
    'Clip-Marke setzen':
        'Поставить метку клипа',
    'Clip-Marke {n} bei {pos} gesetzt.':
        'Метка клипа {n} поставлена в {pos}.',
    'Keine Aufnahme läuft – keine Clip-Marke gesetzt.':
        'Запись не идёт — метка клипа не поставлена.',
    'Aufnahmen':
        'Записи',
    'Aufnahmen einrichten …':
        'Настроить записи…',
    'Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).':
        'Открывает настройки записи (папка, подключение).',
    'Platte nicht angeschlossen':
        'диск не подключён',
    'kein Ordner gewählt':
        'папка не выбрана',
    'Platz wird gemessen …':
        'измерение места…',
    '{n} mit Marke':
        'с меткой: {n}',
    'älteste {date}':
        'самая старая {date}',
    '{size} frei':
        'свободно {size}',
    '1 Aufnahme':
        '1 запись',
    '{n} Aufnahmen':
        'Записи: {n}',
    'Abspielen':
        'Воспроизвести',
    'Alle Aufnahmen':
        'Все записи',
    'Aufnahme fehlt: {file}':
        'Запись отсутствует: {file}',
    'Aufnahme gelöscht: {file}':
        'Запись удалена: {file}',
    'Aufnahme löschen':
        'Удалить запись',
    'Aufnahme nicht gelöscht ({error}): {file}':
        'Запись не удалена ({error}): {file}',
    'Aufnahme wird behalten: {file}':
        'Запись сохраняется навсегда: {file}',
    'Aufnahme wird nicht mehr behalten: {file}':
        'Запись больше не сохраняется навсегда: {file}',
    'Aufnahme-Laufwerk nicht angeschlossen.':
        'Диск для записей не подключён.',
    'Aufnahmeordner öffnen':
        'Открыть папку записей',
    'Behalten':
        'Сохранять',
    'Beschädigt':
        'Повреждена',
    'Datei':
        'Файл',
    'Einschalten unter Einstellungen → Aufnahmen.':
        'Включите в «Настройки → Записи».',
    'Im Explorer zeigen':
        'Показать в проводнике',
    'Keine Marken – F8 während der Runde setzt eine.':
        'Меток нет — F8 во время раунда ставит метку.',
    'Marken: {list}':
        'Метки: {list}',
    'Mit Marke':
        'С меткой',
    'Nicht mehr behalten':
        'Не сохранять',
    'Noch kein Aufnahmeordner gewählt.':
        'Папка записей ещё не выбрана.',
    'fehlt':
        'отсутствует',
    '{file} von der Platte löschen?':
        'Удалить {file} с диска?',
    'Spielt die markierte Aufnahme im Standard-Videoplayer ab.':
        'Воспроизводит выбранную запись в видеоплеере по умолчанию.',
    'Öffnet den Explorer mit der markierten Datei.':
        'Открывает проводник с выделенным выбранным файлом.',
    'Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal drücken hebt es auf.':
        'Сохраняемая запись никогда не удаляется очисткой, когда диску нужно место. Нажмите снова, чтобы отменить.',
    'Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.':
        'Удаляет выбранную запись (и её предзапись) с диска — после подтверждения.',
    'Öffnet den Aufnahmeordner im Explorer.':
        'Открывает папку записей в проводнике.',
    'Farming-Runden im Unterordner „Farming“ ablegen':
        'Класть фарм-раунды в подпапку «Farming»',
    'Runden, die das Programm als Farming erkennt (Crossplay aus oder die Farming-Region), landen im Unterordner „Farming“ des Aufnahmeordners statt zwischen den normalen Runden. Clips gehen immer in den Ordner „Clips“.':
        'Раунды, которые программа распознаёт как фарм (кроссплей выключен или регион фарма), попадают в подпапку «Farming» папки записей, а не к обычным раундам. Клипы всегда попадают в папку «Clips».',
    'Crossplay-Anzeige nicht lesbar – die Runde zählt nicht als Farming (Ausschnitt in debug/lobby).':
        'Индикатор кроссплея не читается — раунд не считается фармом (фрагмент в debug/lobby).',
    'Rolle für {n} Runden auf {role} geändert.':
        'Роль раундов ({n}) изменена на {role}.',
    '{n} Runden aus der Statistik löschen?':
        'Удалить раунды ({n}) из статистики?',
    '{n} Runden gelöscht.':
        'Удалено раундов: {n}.',
    '{n} Runden zählen jetzt als Farming-Runden.':
        'Раунды ({n}) теперь считаются фарм-раундами.',
    '{n} Runden zählen wieder als normale Runden.':
        'Раунды ({n}) снова считаются обычными.',
    'Clip bearbeiten …':
        'Изменить клип…',
    'Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.':
        'Открывает редактор клипов для выбранной записи: предпросмотр, шкала времени с метками, задать начало/конец, сохранить отрезок как MP4 в папку «Clips».',
    'Clip bearbeiten – {name}':
        'Изменить клип — {name}',
    "Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)": "Быстро (вся запись без перекодирования, укороченное режется точно)",
    'Genau (Bild neu kodiert, dauert etwas)':
        'Точно (изображение перекодируется, занимает время)',
    '5 Sekunden vor (Shift+→)':
        '5 секунд вперёд (Shift+→)',
    '5 Sekunden zurück (Shift+←)':
        '5 секунд назад (Shift+←)',
    '▶ Abspielen':
        '▶ Воспроизвести',
    '⏸ Pause':
        '⏸ Пауза',
    'Abspielen / Pause (Leertaste)':
        'Воспроизведение / пауза (пробел)',
    'Start setzen':
        'Задать начало',
    'Ende setzen':
        'Задать конец',
    'Der Clip beginnt am Abspielkopf (Taste I).':
        'Клип начинается с позиции воспроизведения (клавиша I).',
    'Der Clip endet am Abspielkopf (Taste O).':
        'Клип заканчивается на позиции воспроизведения (клавиша O).',
    'Zur Marke ▸':
        'К метке ▸',
    'Marken (F8)':
        'Метки (F8)',
    'Clip um Marke':
        'Клип вокруг метки',
    'Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der nächsten am Abspielkopf) und endet {after} s danach.':
        'Клип начинается за {before} с до выбранной метки (если не выбрана — ближайшей к позиции воспроизведения) и заканчивается через {after} с после неё.',
    'Springt zur nächsten F8-Marke (Taste M).':
        'Переходит к следующей метке F8 (клавиша M).',
    'Clip: {start} – {end} ({length} s)':
        'Клип: {start} – {end} ({length} с)',
    'Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows).':
        'Воспроизводить звук записи вместе с предпросмотром (Windows).',
    'Ton im Clip':
        'Звук в клипе',
    'Abspielkopf hierher':
        'Позиция воспроизведения сюда',
    'Als Custom Game':
        'Как своя игра',
    'Als Killer-Runde':
        'Как раунд за убийцу',
    'Als Survivor-Runde':
        'Как раунд за выжившего',
    'Ausblenden':
        'Скрыть',
    'Bild':
        'Изображение',
    'Clip beginnt hier':
        'Клип начинается здесь',
    'Clip endet hier':
        'Клип заканчивается здесь',
    'Dunkle Fläche dahinter':
        'Тёмный фон за ним',
    'Grösse zurücksetzen':
        'Сбросить размер',
    'Standbild gespeichert: {file}':
        'Стоп-кадр сохранён: {file}',
    'Standbild hier speichern':
        'Сохранить стоп-кадр здесь',
    'Standbild nicht gespeichert.':
        'Стоп-кадр не сохранён.',
    '{n} Runden löschen':
        'Удалить раунды: {n}',
    'Grosser Editor …':
        'Большой редактор…',
    'Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle und allen Tasten.':
        'Открывает клип в отдельном окне — с цензурой, уровнем для каждого источника звука и всеми клавишами.',
    'Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton.':
        'Голосовой чат Discord — дорожка OBS 3. Выкл. = в клипе нет звука Discord.',
    'Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird).':
        'Ваш микрофон — дорожка OBS 4 (только если OBS его записывает).',
    'Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen).':
        'Уровень этого источника в клипе (100 % = как записано).',
    'Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).':
        'Одна аудиодорожка — для микширования OBS должен записывать дорожки 1–4 (Настройки → Записи).',
    'ohne Ton':
        'без звука',
    'Ton neu gemischt':
        'звук перемикширован',
    'Clip speichern':
        'Сохранить клип',
    'Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen.':
        'Записывает отрезок как MP4 в папку «Clips» рядом с записями.',
    'Clips-Ordner öffnen':
        'Открыть папку клипов',
    'Öffnet den Ordner „Clips“ im Explorer.':
        'Открывает папку «Clips» в проводнике.',
    'Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau.':
        'Файл не читается или нет ffmpeg — без предпросмотра.',
    'Clips-Ordner nicht anlegbar: {error}':
        'Не удаётся создать папку клипов: {error}',
    'Schreibe {file} …':
        'Запись {file}…',
    'Clip gespeichert: {file}':
        'Клип сохранён: {file}',
    'Clip nicht gespeichert: {why}':
        'Клип не сохранён: {why}',
    '(Sofort-Clip)':
        '(мгновенный клип)',
    'Aufnahme schon am Ladebildschirm starten':
        'Начинать запись на экране загрузки',
    'Aufnahme-Laufwerk nicht angeschlossen':
        'Диск для записей не подключён',
    'Clip':
        'Клип',
    'DBD':
        'DBD',
    'Discord':
        'Discord',
    'F8 speichert die letzten Sekunden als Sofort-Clip':
        'F8 сохраняет последние секунды как мгновенный клип',
    'Kein Sofort-Clip: {why}':
        'Нет мгновенного клипа: {why}',
    'Ladebildschirm vorbei – das Match beginnt.':
        'Экран загрузки окончен — матч начинается.',
    'Mikrofon':
        'Микрофон',
    'Spiel':
        'Игра',
    'Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner':
        'Запись — с экрана загрузки, ожидание баннера карты',
    'Nimmt die Runde auf (seit dem Ladebildschirm)':
        'Запись раунда (с экрана загрузки)',
    'OBS hat den Puffer nicht gespeichert':
        'OBS не сохранил буфер',
    'Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}':
        'Мгновенный клип не вырезан – сохранён весь буфер: {file}',
    'YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand.':
        'YouTube: весь буфер не загружается сам, только вручную.',
    'Clip nicht geschnitten':
        'Клип не вырезан',
    'Der ganze Puffer ist behalten: {file}':
        'Сохранён весь буфер: {file}',
    'Sofort-Clip gespeichert ({n} s): {file}':
        'Мгновенный клип сохранён ({n} с): {file}',
    'Ton in OBS einstellen, sobald DBD startet:':
        'Настроить звук в OBS, как только запускается DBD:',
    'Ton in OBS nicht eingestellt: {error}':
        'Звук в OBS не настроен: {error}',
    'OBS bereit – Runden werden aufgenommen. {problem}':
        'OBS готов — раунды записываются. {problem}',
    'Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)':
        'Для микширования звука в редакторе клипов в OBS: Настройки → Вывод → Режим вывода «Расширенный» → вкладка «Запись» → отметьте аудиодорожки 1–5 (1 всё, 2 игра, 3 Discord, 4 микрофон, 5 фон)',
    'Jede Tonquelle auf eine eigene OBS-Tonspur':
        'Каждый источник звука на своей дорожке OBS',
    'Sofort-Clip (F8) mit Ton von:':
        'Мгновенный клип (F8) со звуком из:',
    'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.':
        'Как в Medal: программа назначает каждый источник звука в OBS на дорожку 1 (всё — играет в любом плеере) и на свою дорожку: только DBD — 2, Discord — 3, микрофон — 4, любой другой источник звука в OBS (например, Spotify, браузер) — 5 = фон. Звук рабочего стола Windows содержит и DBD, и Discord, поэтому он только на дорожке 1. В редакторе клипов вы включаете или выключаете каждый источник и задаёте его уровень; ffmpeg сводит их при сохранении. OBS записывает дорожки только в режиме вывода «Расширенный» с отмеченными аудиодорожками 1–5 (MKV или MP4, не FLV); программа проверяет это при запуске DBD и сообщает, но ничего не меняет в профиле OBS. Выкл. = дорожки остаются как настроены в OBS.',
    'Nur der Ton von DBD im Sofort-Clip.':
        'Только звук DBD в мгновенном клипе.',
    'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Звук Discord (голосовой чат) в записи или мгновенном клипе. Все участники разговора должны согласиться на запись.',
    'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Ваш микрофон — источник «Mic/Aux» в OBS или его дорожка в мгновенном клипе. Все участники разговора должны согласиться на запись.',
    'Stimmen in der Aufnahme':
        'Голоса в записи',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        'В ваших записях могут быть слышны и другие люди — через Discord, микрофон или звук рабочего стола. Пожалуйста, предупредите их заранее и записывайте, только если согласны все участники разговора; во многих странах это обязательно. То же касается мгновенных клипов (F8) и загрузок на YouTube.',
    'Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Как убрать Discord: если OBS пишет каждый источник звука на свою дорожку, выключите Discord в редакторе клипов и сохраните заново — новый файл будет без Discord. Сама запись и мгновенный клип сохраняют звук. Что из этого попадает на YouTube, задаётся в «Настройки → Подключения → YouTube».',
    'Ändern: Einstellungen → Aufnahmen.':
        'Изменить: Настройки → Записи.',
    'Nur den hörbaren Ton hochladen':
        'Загружать только слышимый звук',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.':
        'Все участники разговора должны согласиться на запись — загружается не больше одной звуковой дорожки. Discord и микрофон есть в ней, если они были выбраны для клипа, а для раундов — если выбраны для мгновенных клипов.',
    'für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)':
        'для звука не выбран ни один источник («Настройки → Записи → Мгновенный клип (F8) со звуком из»)',
    'bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch':
        'нет уверенности, что первая звуковая дорожка этого клипа содержит только выбранные источники. Без галочки «Загружать только слышимый звук» он загружается со всеми звуковыми дорожками',
    'die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        'выбранные источники звука в этой записи нельзя разделить. Без галочки «Загружать только слышимый звук» она загружается со всеми звуковыми дорожками',
    'ffmpeg fehlt':
        'нет ffmpeg',
    'die Datei lässt sich nicht lesen':
        'файл не читается',
    'die Kopie mit nur einer Tonspur ist nicht gelungen':
        'не удалось создать копию с одной звуковой дорожкой',
    'der Ordner für die Kopie ist nicht benutzbar':
        'папку для копии нельзя использовать',
    'zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur':
        'на {drive} мало места для копии с одной звуковой дорожкой',
    'YouTube: bereitet den Upload vor (nur eine Tonspur)':
        'YouTube: подготовка загрузки (только одна звуковая дорожка)',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all ihren Tonspuren, auch Discord und Mikrofon.':
        'Все участники разговора должны согласиться на запись — файл загружается со всеми звуковыми дорожками, включая Discord и микрофон.',
    'Hintergrund':
        'Фон',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.':
        'Другие программы со своим источником звука в OBS (например, Spotify, браузер) — дорожка OBS 5. Звук рабочего стола Windows содержит и DBD, и Discord и находится только на дорожке 1.',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.':
        'Другие программы со своим источником звука в OBS (например, Spotify, браузер) в мгновенном клипе — дорожка OBS 5.',
    'Tonquelle angelegt: {name}':
        'Источник звука создан: {name}',
    'Farming-Aufnahmen löschen nach':
        'Удалять фарм-записи через',
    'nie':
        'никогда',
    '{n} Tagen':
        '{n} дн.',
    'Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}':
        'Удалены старые фарм-записи (старше {days} дн.): {n}',
    '{name} – keine Quelle':
        '{name} — нет источника',
    '{name} – in OBS aus':
        '{name} — выключен в OBS',
    'In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf Spur 5.':
        'У OBS не было фонового источника для этой записи. Для Spotify, браузера и т. п. добавьте в OBS захват звука приложения для каждой программы — программа поместит его на дорожку 5.',
    'Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen ausgeschaltet.':
        'Этот источник звука был выключен в «Настройки → Записи», когда шла эта запись.',
    'Tonquelle {name} hört jetzt auf {exe}':
        'Источник звука {name} теперь слушает {exe}',
    'Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}':
        'На дорожке 5 (фон), а не с игрой/Discord/микрофоном: {names}',
    'Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.':
        'На дорожке {n} за всю запись ничего не слышно.',
    'Tonquelle zur Szene „{scene}“ hinzugefügt: {name}':
        'Источник звука добавлен в сцену «{scene}»: {name}',
    'Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        'Источник звука снова показан в сцене «{scene}»: {name}',
    '{name} (Spur {n})':
        '{name} (дорожка {n})',
    'Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'Тишина в этой записи: {names} — OBS ничего там не записал. Проверьте в OBS: источник в записываемой сцене, звук не отключён, дорожка отмечена.',
    '{name} – still':
        '{name} — тишина',
    'Nur der Ton von Dead by Daylight – OBS-Spur 2.':
        'Только звук Dead by Daylight — дорожка OBS 2.',
    'Match nicht gestartet':
        'Матч не начался',
    'Unbekannte Map':
        'Неизвестная карта',
    'Wiederholungspuffer in OBS läuft nicht':
        'Буфер повтора OBS не работает',
    'Übriger Desktop-Ton':
        'Прочий звук рабочего стола',
    'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8 сохраняет буфер повтора OBS и кладёт его последние секунды как MP4 в папку «Clips» — изображение без перекодирования, секунды работы. Дорожка 1 — выбранное ниже сведение звука (играет везде), за ней идут собственные дорожки буфера для редактора клипов. Буфер повтора нужно настроить в OBS. F8 по-прежнему ставит метку в записи раунда.',
    'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.':
        'Программа создаёт в текущей сцене OBS по одному захвату звука приложения для DBD и Discord (один раз) и включает или отключает звук источников по выбору — при запуске DBD и при каждом изменении здесь, в том числе посреди раунда. Захват выполняет OBS, программа DBD не трогает. Нужен OBS 28 или новее.',
    'Ton des Spiels in der Aufnahme.':
        'Звук игры в записи.',
    'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Всё, что вы слышите на ПК (музыка, браузер, системные звуки, а также Discord) — источник OBS «Звук рабочего стола». Все участники разговора должны согласиться на запись.',
    'Als Farming markieren':
        'Отметить как фарм',
    'Grund':
        'Причина',
    'Ist Farming':
        'Это фарм',
    'Kein Farming':
        'Не фарм',
    'Alle als Farming':
        'Всё как фарм',
    'Alle ignorieren':
        'Игнорировать все',
    'Custom Game, laut Stats-Seite öffentlich':
        'Своя игра, публичная на странице статистики',
    'kurze Serie, gleicher Gegner':
        'короткая серия, тот же противник',
    '{n} Runden bleiben normale Runden (kein Farming).':
        'Раунды ({n}) остаются обычными (не фарм).',
    'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.':
        'Отмечает каждый раунд списка как фарм-раунд (сначала спрашивает) — как «Это фарм» для каждого.',
    'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.':
        'Больше никогда не предлагать раунды из списка — они остаются как есть.',
    'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.':
        'Выбранные раунды списка — фарм-раунды (и больше не свои игры); их записи переносятся в папку «Farming». Вернуть: «Фарм вкл./выкл.» в «Последних раундах».',
    'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.':
        'Выбранные раунды списка — обычные раунды; они остаются как есть и больше никогда не предлагаются.',
    'Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB.':
        'Discord: 10 МБ без Nitro, Nitro Basic 50 МБ, Nitro 500 МБ.',
    'Format':
        'Формат',
    'Für Discord (passt unter die Zielgrösse)':
        'Для Discord (влезает в целевой размер)',
    'Gespeichert: {file} ({mb} MB)':
        'Сохранено: {file} ({mb} МБ)',
    'Ignorieren':
        'Игнорировать',
    'Runden nicht geändert: {error}':
        'Раунды не изменены: {error}',
    'Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück.':
        'Воспроизводит ровно клип и затем возвращается к его началу.',
    'Zeigt den zuletzt gespeicherten Clip im Explorer.':
        'Показывает последний сохранённый клип в проводнике.',
    '{n} Runden als Farming markiert.':
        'Отмечено как фарм раундов: {n}.',
    '{n} Runden als Farming-Runden markieren?':
        'Отметить раунды ({n}) как фарм-раунды?',
    '{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.':
        'Раунды ({n}) похожи на фарм: {reasons}. Последний: {map}, {when}.',
    '{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 so erkannt)':
        '{n} сохранены как свои игры, но на странице статистики это публичные матчи (так читалось до версии 1.5.5)',
    '{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter':
        '{n} коротких раундов (до {min} мин) подряд против одного персонажа',
    '{n} mit allen vier Punktekategorien voll':
        '{n} со всеми четырьмя заполненными категориями очков',
    'alle vier Punktekategorien voll':
        'все четыре категории очков заполнены',
    'Farming?':
        'Фарм?',
    'Runden sehen nach Farming aus':
        'раунды похожи на фарм',
    'Farming prüfen …':
        'Проверить фарм…',
    'Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming aussehen – dort markieren oder ignorieren.':
        'Открывает обзор статистики со строкой, объясняющей, почему эти раунды похожи на фарм — отметьте или проигнорируйте их там.',
    'etwa {mb} MB':
        'около {mb} МБ',
    'wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB':
        'станет {h}p {fps} fps, ≈ {kbps} кбит/с, меньше {mb} МБ',
    '≤ {n} MB':
        '≤ {n} МБ',
    '▶ Clip ansehen':
        '▶ Смотреть клип',
    'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.':
        'Отмечает все эти раунды как фарм-раунды (больше не свои игры); их записи переносятся в папку «Farming». Вернуть по одному: «Фарм вкл./выкл.» в «Последних раундах».',
    'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.':
        'Больше не предлагать эти раунды — они остаются как есть.',
    'Alle':
        'Все',
    'BP/h':
        'BP/ч',
    'BP/h mit Wartezeit':
        'BP/ч с ожиданием',
    'Bloodpoints':
        'Очки крови',
    'Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; „Farming ausblenden“ rechnet hier ohne Farming-Runden.':
        'Очки крови со страницы статистики. BP/ч = в час в матче; с ожиданием = в час матча и поиска вместе. Сколько приносит один фарм — на вкладке «Фарм»; «Скрыть фарм» исключает здесь фарм-раунды.',
    'Bloodpoints pro Stunde':
        'Очки крови в час',
    'Summe':
        'Всего',
    'mit Wartezeit {bp}':
        'с ожиданием {bp}',
    'Rekorde':
        'Рекорды',
    'Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. Eine Sitzung endet nach 45 Minuten ohne Runde.':
        'Серии считают раунды с результатом со страницы статистики по порядку времени — «текущая» — это серия самых новых раундов выборки. Лучшая неделя — от {n} раундов с результатом. Сессия заканчивается после 45 минут без раунда.',
    'Noch keine Runden in dieser Auswahl.':
        'В этой выборке пока нет раундов.',
    'aktuell {n}':
        'текущая {n}',
    'zuletzt {date}':
        'последний раз {date}',
    'Ø {kills} Kills · {n} Runden als {killer}':
        'Ср. {kills} убийств · раунды за {killer}: {n}',
    '{share} entkommen · {n} Runden gegen {killer}':
        'побеги {share} · раунды против {killer}: {n}',
    'Entkommen-Serie {n}':
        'Серия побегов: {n}',
    'Entkommen-Serie':
        'Серия побегов',
    'Beste Woche als Killer':
        'Лучшая неделя за убийцу',
    'ab {date} · {n} Runden':
        'с {date} · раунды: {n}',
    'ab {n} Killer-Runden in einer Woche':
        'от {n} раундов за убийцу за неделю',
    'Beste Woche als Survivor':
        'Лучшая неделя за выжившего',
    'ab {n} Survivor-Runden in einer Woche':
        'от {n} раундов за выжившего за неделю',
    'Meiste Runden an einem Tag':
        'Больше всего раундов за день',
    'Längste Sitzung':
        'Самая долгая сессия',
    'Längste Runde':
        'Самый долгий раунд',
    'Auch Lobby, Suche und Menü anzeigen':
        'Показывать также лобби, поиск и меню',
    'In der Lobby':
        'В лобби',
    'Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.':
        'Выкл. = статус появляется только во время раунда; иначе пока работает DBD — также «Поиск матча», «В лобби» и «В меню».',
    'Ø pro Runde':
        'ср. за раунд',
    'BP/h im Match':
        'BP/ч в матче',
    'Spielzeit laut Stats-Seite':
        'время игры со страницы статистики',
    'Match und Suche zusammen':
        'матч и поиск вместе',
    'Beste Runde':
        'Лучший раунд',
    'Ø BP als Killer':
        'ср. BP за убийцу',
    'Ø BP als Survivor':
        'ср. BP за выжившего',
    '{when}: Ø {bp} BP · {n} Runden · Summe {sum}':
        '{when}: ср. {bp} BP · раунды: {n} · всего {sum}',
    'Ø Bloodpoints pro Runde {per}':
        'Ср. очки крови за раунд {per}',
    'Keine Runden mit Bloodpoints in dieser Auswahl.':
        'В этой выборке нет раундов с очками крови.',
    'Verpixelt':
        'Пикселизация',
    'Verwischt':
        'Размытие',
    'Schwarz':
        'Чёрный',
    'Zensieren':
        'Цензура',
    'Beim Speichern anwenden':
        'Применять при сохранении',
    'Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das Bild neu kodiert, auch im Format „Schnell“).':
        'Области скрываются в сохранённом клипе (для этого изображение перекодируется, даже в формате «Быстро»).',
    'Kasten zeichnen':
        'Нарисовать область',
    'Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        'Выделите область на изображении; области можно перемещать и менять их размер, потянув за край. Нажмите снова, чтобы завершить инструмент.',
    'Namen links unten':
        'Имена внизу слева',
    'Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        'Ставит область туда, где DBD показывает имена выживших (внизу слева на картинке игры) — при необходимости сдвиньте её.',
    'Kasten entfernen':
        'Удалить область',
    'Entfernt den markierten Kasten (Taste Entf).':
        'Удаляет выбранную область (клавиша Del).',
    'Alle entfernen':
        'Удалить все',
    'Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ lässt dich einen aufziehen.':
        'Областей пока нет. «Имена» ставит одну на имена выживших, «Нарисовать область» позволяет выделить её самим.',
    '{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.':
        'Областей: {n} — тянуть = переместить, тянуть за край = размер, щелчок = выбрать.',
    '{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.':
        'Запомнено областей: {n} — они действуют и для следующего клипа.',
    'mit Zensur neu kodiert (wie „Genau“)':
        'перекодировано для цензуры (как «Точно»)',
    'Retusche (aus der Umgebung übermalt)':
        'Ретушь (закрашивается по окружению)',
    'Spotify':
        'Spotify',
    '„Als nächstes“ aus Spotify in der Musikkarte zeigen':
        'Показывать «Далее» из Spotify на музыкальной карточке',
    'Client-ID':
        'Идентификатор клиента',
    'Developer-Dashboard öffnen':
        'Открыть панель разработчика',
    'Mit Spotify verbinden':
        'Подключить Spotify',
    'Spotify-Verbindung trennen':
        'Отключить Spotify',
    'Spotify: öffne die Anmeldung im Browser …':
        'Spotify: открытие входа в браузере…',
    'YouTube':
        'YouTube',
    'Privat':
        'Частный',
    'Nicht gelistet':
        'По ссылке',
    'Öffentlich':
        'Открытый',
    'Client-Secret':
        'Секрет клиента',
    'Sichtbarkeit':
        'Доступ',
    'Clips automatisch auf YouTube hochladen':
        'Автоматически загружать клипы на YouTube',
    'Google Cloud Console öffnen':
        'Открыть консоль Google Cloud',
    'Client-Datei laden …':
        'Загрузить файл клиента…',
    'Client-Datei laden':
        'Загрузить файл клиента',
    'Client-Datei von Google laden':
        'Загрузите файл клиента от Google',
    'Das ist keine Client-Datei von Google ({error}).':
        'Это не файл клиента от Google ({error}).',
    'YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.':
        'YouTube: Client ID и client secret взяты из {file} — теперь нажмите «Подключить YouTube».',
    'YouTube: Client-Daten aus {file} übernommen.':
        'YouTube: данные клиента взяты из {file}.',
    'Datei zu gross':
        'файл слишком большой',
    'nicht lesbar: {error}':
        'не читается: {error}',
    'kein JSON: {error}':
        'не JSON: {error}',
    'kein JSON-Objekt':
        'не объект JSON',
    'OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen':
        'OAuth-клиент типа «Web application» — создайте в консоли Cloud клиент типа «Desktop app»',
    'kein Abschnitt „installed“':
        'нет раздела «installed»',
    'Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com':
        'Client ID отсутствует или не заканчивается на .apps.googleusercontent.com',
    'Client-Secret fehlt':
        'нет client secret',
    'Mit YouTube verbinden':
        'Подключить YouTube',
    '{n} warten, bis ihr Aufnahmeordner wieder gewählt ist':
        'ждут, пока снова не будет выбрана их папка записей: {n}',
    'Uploads anderer Ordner herausnehmen …':
        'Убрать загрузки других папок …',
    'Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die Dateien selbst bleiben.':
        'Эти загрузки относятся к другой папке записей и ждут, пока её снова не выберут. Убирает их все из очереди после вопроса; сами файлы остаются.',
    'Uploads anderer Ordner':
        'Загрузки других папок',
    '{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? Die Dateien selbst bleiben, wo sie sind.':
        'Загрузок, которые ждут, пока снова не будет выбрана их папка записей: {n}.\n\nУбрать их все из очереди? Сами файлы останутся на месте.',
    'Herausnehmen':
        'Убрать',
    'YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.':
        'YouTube: загрузок других папок убрано из очереди: {n}.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder in der Warteschlange.':
        'YouTube: это ещё не сохранено. Если Fog Scout закроется раньше, при следующем запуске они снова будут в очереди.',
    'dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner':
        'этот же файл уже ждёт, из другой папки записей',
    'YouTube-Verbindung trennen':
        'Отключить YouTube',
    'Auf YouTube hochladen':
        'Загрузить на YouTube',
    'YouTube-Link kopieren':
        'Копировать ссылку YouTube',
    'Auf YouTube öffnen':
        'Открыть на YouTube',
    'YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen.':
        'YouTube: введите Client ID (…apps.googleusercontent.com) и client secret.',
    'YouTube: öffne die Anmeldung im Browser …':
        'YouTube: открытие входа в браузере…',
    'Hochgeladen: {file}':
        'Загружено: {file}',
    'YouTube: nicht hochgeladen – {file}: {why}':
        'YouTube: не загружено — {file}: {why}',
    'YouTube: in die Warteschlange – {file}':
        'YouTube: в очереди — {file}',
    'YouTube-Link kopiert.':
        'Ссылка YouTube скопирована.',
    'Clip: {what}':
        'Клип: {what}',
    'Dauer {d}':
        'Длительность {d}',
    'Aufgenommen mit Fog Scout':
        'Записано с Fog Scout',
    'keine Upload-Sitzung erhalten':
        'сеанс загрузки не получен',
    'Antwort ohne Video-ID':
        'ответ без ID видео',
    'nicht angemeldet':
        'вход не выполнен',
    'Datei nicht gefunden':
        'файл не найден',
    'Aufnahmeordner nicht da':
        'папки записей нет',
    'YouTube: aus':
        'YouTube: выкл.',
    'YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken.':
        'YouTube: не подключено — нажмите «Подключить YouTube».',
    'Mit YouTube verbunden – du kannst dieses Fenster schliessen.':
        'Подключено к YouTube — это окно можно закрыть.',
    'Google hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Google отклонил вход — это окно можно закрыть.',
    'YouTube: Anmeldung nicht möglich – {error}':
        'YouTube: вход невозможен — {error}',
    'YouTube: Browser nicht geöffnet – {error}':
        'YouTube: браузер не открылся — {error}',
    'YouTube: Anmeldung abgelehnt ({error})':
        'YouTube: вход отклонён ({error})',
    'YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als „Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen.':
        'YouTube: Google не выдал постоянный токен — создайте OAuth-клиент как «Desktop app» в консоли Cloud и опубликуйте экран согласия.',
    'YouTube: verbunden':
        'YouTube: подключено',
    'YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: вход истёк — нажмите «Подключить YouTube» ещё раз.',
    'YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind':
        'YouTube: в очереди {n} — ожидание, пока не закончатся лобби и раунд',
    'YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, neuer Versuch ab {when}':
        'YouTube: в очереди {n} — ваш канал достиг дневного лимита загрузок, новая попытка в {when}',
    'YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}':
        'YouTube: в очереди {n} — дневная квота исчерпана, продолжение в {when}',
    'YouTube: lädt hoch ({pct} %)':
        'YouTube: загрузка ({pct} %)',
    'YouTube: hochgeladen':
        'YouTube: загружено',
    'YouTube: hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: загружено, но не в плейлист — {why}',
    'YouTube: nicht hochgeladen – {why}':
        'YouTube: не загружено — {why}',
    'YouTube: hochgeladen – {file}':
        'YouTube: загружено — {file}',
    'YouTube: {error} – neuer Versuch in {s} s':
        'YouTube: {error} — повтор через {s} с',
    'YouTube: {n} in der Warteschlange – {why}':
        'YouTube: в очереди {n} — {why}',
    'Uploads in Playlists einsortieren':
        'Распределять загрузки по плейлистам',
    'Playlists laden':
        'Загрузить плейлисты',
    'Clips in':
        'Клипы в',
    'Runden in':
        'Раунды в',
    'YouTube: lade Playlists …':
        'YouTube: загрузка плейлистов…',
    'YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken.':
        'YouTube: сначала отметьте «Распределять загрузки по плейлистам».',
    'YouTube: {n} Playlists geladen – im Kasten auswählen':
        'YouTube: загружено плейлистов: {n} — выберите их в списке',
    'YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen':
        'YouTube: на канале нет плейлистов — сначала создайте плейлист на YouTube',
    'YouTube: Playlists nicht geladen – {why}':
        'YouTube: плейлисты не загружены — {why}',
    'YouTube: {file} in die Playlist einsortiert':
        'YouTube: {file} добавлен в плейлист',
    'YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: {file} загружен, но не в плейлист — {why}',
    'Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken':
        'нет разрешения — нажмите «Подключить YouTube» ещё раз',
    'YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.':
        'YouTube: подключено — для плейлистов нажмите «Подключить YouTube» ещё раз.',
    'Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur Playlists auflisten und Video einsortieren.':
        'После загрузки каждое видео попадает в выбранный плейлист — отдельно для клипов и раундов, оба могут совпадать. Нужно разрешение Google «Управление аккаунтом YouTube» вместо только «Загрузка видео»: после отметки ещё раз нажмите «Подключить YouTube». Программа использует его только для списка плейлистов и добавления видео.',
    'Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue Playlists legst du auf YouTube an und lädst die Liste danach neu.':
        'Загружает с YouTube список ваших плейлистов (1 единица) в оба списка выбора. Новые плейлисты создайте на YouTube, затем загрузите список снова.',
    'YouTube: Fehler – {error}':
        'YouTube: ошибка — {error}',
    'Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.':
        'Каждый новый клип (F8 и из редактора) встаёт в очередь и загружается на ваш канал, как только вы не в лобби и не в раунде — с доступом, выбранным справа, по умолчанию частным. Раунды загружаются только по запросу (правый щелчок в «Записи»). Google разрешает 100 загрузок в день, у вашего канала может быть собственный дневной лимит; остальное ждёт следующего дня. Файл остаётся на диске. Если «Скрыть имена» включено, загружается только копия, в которой закрыты список выживших, имя вверху по центру и ваши области. Она создаётся, пока DBD закрыта.',
    'Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, „YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID und -Secret hier einfügen.':
        'Открывает страницу учётных данных консоли Google Cloud в браузере: создайте проект, включите «YouTube Data API v3», создайте OAuth-клиент «Desktop app», вставьте сюда Client ID и secret.',
    'Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt sich der Zugriff ebenfalls entfernen.':
        'Забывает согласие Google на этом ПК; очередь ждёт, пока вы снова не подключитесь. В аккаунте Google в разделе «Безопасность → Сторонние приложения» доступ тоже можно удалить.',
    'Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent reicht; der Link erscheint danach im Rechtsklick-Menü.':
        'Ставит выбранный файл в очередь YouTube (доступ — как в настройках, по умолчанию частный). Загружается, как только вы не в лобби и не в раунде и позволяет дневная квота; затем ссылка появляется в меню правого щелчка.',
    'Spotify: Client-ID sieht falsch aus – erwartet werden 32 Zeichen aus 0–9 und a–f (Dashboard → deine App → Settings → Basic Information → Client ID).':
        'Spotify: Client ID выглядит неверным — ожидается 32 символа из 0–9 и a–f (панель → ваше приложение → Settings → Basic Information → Client ID).',
    'ALS NÄCHSTES':
        'ДАЛЕЕ',
    'Unter dem Lied':
        'Под песней',
    'Rechts neben dem Lied':
        'Справа от песни',
    'Als nächstes':
        'Далее',
    'Anzahl Titel':
        'Показывать треков',
    'Die Liste kommt aus Spotify – einrichten unter Einstellungen → Verbindungen → Spotify.':
        'Список берётся из Spotify — настройте его в «Настройки → Подключения → Spotify».',
    'Spotify: aus':
        'Spotify: выкл.',
    'Spotify: Client-ID fehlt – im Developer-Dashboard anlegen und hier eintragen.':
        'Spotify: нет Client ID — создайте его в панели разработчика и введите здесь.',
    'Spotify: nicht verbunden – „Mit Spotify verbinden“ klicken.':
        'Spotify: не подключено — нажмите «Подключить Spotify».',
    'Spotify: Anmeldung im Browser offen – dort bei Spotify anmelden und zustimmen …':
        'Spotify: вход открыт в браузере — войдите там в Spotify и дайте согласие…',
    'Spotify: Port {port} ist belegt – Anmeldung nicht möglich.':
        'Spotify: порт {port} занят — вход невозможен.',
    'Spotify: Browser konnte nicht geöffnet werden ({error})':
        'Spotify: не удалось открыть браузер ({error})',
    'Spotify: Anmeldung fehlgeschlagen ({error})':
        'Spotify: ошибка входа ({error})',
    'Spotify: Anmeldung abgelehnt ({error})':
        'Spotify: вход отклонён ({error})',
    'Spotify: keine Antwort vom Browser – Anmeldung abgebrochen.':
        'Spotify: нет ответа от браузера — вход отменён.',
    'Spotify: verbunden':
        'Spotify: подключено',
    'Spotify: Anmeldung abgelaufen – bitte neu verbinden.':
        'Spotify: вход истёк — подключитесь снова.',
    'Spotify: kein Zugriff ({error}) – ist dein Spotify-Konto in der Developer-App unter „User Management“ eingetragen?':
        'Spotify: нет доступа ({error}) — указан ли ваш аккаунт Spotify в приложении разработчика в «User Management»?',
    'Spotify: Fehler – {error}':
        'Spotify: ошибка — {error}',
    'Spotify: Kontingent der Developer-App aufgebraucht – „Als nächstes“ pausiert bis {time}.':
        'Spotify: квота приложения разработчика исчерпана — «Далее» на паузе до {time}.',
    'keine Antwort mit Token':
        'нет ответа с токеном',
    'Mit Spotify verbunden – du kannst dieses Fenster schliessen.':
        'Подключено к Spotify — это окно можно закрыть.',
    'Spotify hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Spotify отклонил вход — это окно можно закрыть.',
    'Die nächsten Titel deiner Spotify-Warteschlange unter oder neben dem laufenden Lied. Braucht eine eigene App im Spotify-Developer-Dashboard (Client-ID) und einmal die Anmeldung im Browser; nur solange Spotify spielt.':
        'Следующие треки вашей очереди Spotify под текущей песней или рядом с ней. Нужно своё приложение в панели разработчика Spotify (Client ID) и один вход в браузере; только пока играет Spotify.',
    'Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie unten angegeben eintragen, die Client-ID kopieren und links einfügen.':
        'Открывает developer.spotify.com/dashboard в браузере: «Create app», введите указанный ниже redirect URI, скопируйте Client ID и вставьте слева.',
    'Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst lässt sich die App unter Konto → Apps ebenfalls entfernen.':
        'Забывает согласие Spotify на этом ПК; список исчезает. В самом Spotify приложение тоже можно удалить в «Аккаунт → Приложения».',
    'Alle Arten':
        'Все виды',
    'Art':
        'Вид',
    'Clip abspielen':
        'Воспроизвести клип',
    'Clip im Editor öffnen …':
        'Открыть клип в редакторе…',
    'Im Editor öffnen …':
        'Открыть в редакторе…',
    'Datei kopieren (zum Einfügen)':
        'Копировать файл (для вставки)',
    'Zur Runde springen':
        'Перейти к раунду',
    'Farming-Runde':
        'Фарм-раунд',
    'Datei fehlt: {file}':
        'Файл отсутствует: {file}',
    '{file} kopiert – mit Strg+V z. B. in Discord einfügen.':
        '{file} скопирован — вставьте его через Ctrl+V, например в Discord.',
    'Die Aufnahme dieser Runde gibt es nicht mehr.':
        'Записи этого раунда больше нет.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start.':
        'Нет ffmpeg (пакет imageio-ffmpeg) — start.bat установит его при следующем запуске.',
    'Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, zensieren, Ton mischen. Gespeichert wird ein neuer Clip, der alte bleibt.':
        'Открывает выбранный клип (в том числе мгновенные клипы F8) в редакторе клипов: обрезать, зацензурить, свести звук. Сохраняется новый клип, старый остаётся.',
    'Clip fehlt: {file}':
        'Клип отсутствует: {file}',
    'Keine Videodatei: {file}':
        'Не видеофайл: {file}',
    'Clip gelöscht: {file}':
        'Клип удалён: {file}',
    'Clip im Explorer zeigen':
        'Показать клип в проводнике',
    'Clip löschen':
        'Удалить клип',
    'Clip nicht gelöscht ({error}): {file}':
        'Клип не удалён ({error}): {file}',
    'Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“.':
        'Нет папки записей — клипы хранятся в её папке «Clips».',
    'Länge':
        'Длительность',
    'Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel.':
        'Клипов пока нет — «Изменить клип…» у раунда или F8 в игре.',
    'Sofort-Clip':
        'Мгновенный клип',
    'Sofort-Clips (F8)':
        'Мгновенные клипы (F8)',
    'Standbild':
        'Кадр',
    'Standbilder':
        'Кадры',
    '{n} von {total} Clips':
        'Клипы: {n} из {total}',
    'Spielt den markierten Clip im Standard-Player von Windows ab.':
        'Воспроизводит выбранный клип в плеере Windows по умолчанию.',
    'Öffnet den Explorer mit dem markierten Clip.':
        'Открывает проводник с выбранным клипом.',
    'Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm selbst angelegt hat.':
        'Удаляет выбранный клип с диска — после вопроса. Только файлы, созданные самой программой.',
    'Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.':
        'Открывает в проводнике папку «Clips» рядом с записями.',
    'Clips':
        'Клипы',
    'Graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        'Серые линии в полосах = границы (выкл.) — потяните одну, чтобы включить их',
    'mit kurzer Meldung':
        'с коротким уведомлением',
    'Clip wird gespeichert …':
        'Сохранение клипа…',
    'Die letzten {n} s aus dem Puffer von OBS':
        'Последние {n} с из буфера OBS',
    'Clip gespeichert':
        'Клип сохранён',
    '{n} s · im Tab Aufnahmen → Clips':
        '{n} с · на вкладке «Записи → Клипы»',
    'Kein Clip':
        'Нет клипа',
    'Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; nimmt nie den Fokus.':
        'Показывает маленькое окно уведомления внизу справа для мгновенного клипа (F8) — «Сохранение клипа…», а затем «Клип сохранён» или почему нет. И в игре, без звука; никогда не забирает фокус.',
    'Grenzen oben und unten in den schwarzen Balken':
        'Границы сверху и снизу чёрных полос',
    'Grenzen zurücksetzen':
        'Сбросить границы',
    'Links und rechts gleich':
        'Слева и справа одинаково',
    'In jedem schwarzen Balken (links und rechts) eine Linie oben und eine unten: Karte, Systemwerte, Heute und Musik bleiben dazwischen – z. B. frei für eine FPS-Anzeige oder Benachrichtigungen. Die Karte wird bei Bedarf kleiner.':
        'Линия сверху и линия снизу в каждой чёрной полосе (слева и справа): карта, системные данные, «Сегодня» и музыка остаются между ними — например, чтобы оставить место для счётчика FPS или уведомлений. При необходимости карта уменьшается.',
    'Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.':
        'Перетаскивание линии сдвигает ту же линию в другой полосе.',
    'Setzt alle vier Linien auf 8 % vom Rand zurück.':
        'Возвращает все четыре линии на 8 % от края.',
    'Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.':
        'Тёмно-серый пол со светлым краем — и в игре.',
    'Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken sichtbar. Gilt auch im Spiel.':
        'Тёмно-серый пол — форма карты остаётся видна на чёрной полосе. И в игре.',
    'Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt auch im Spiel.':
        'Тёмно-сиреневый с сиреневым краем, близко к исходному цвету — и в игре.',
    'Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.':
        'Прозрачный пол с тёмным краем — и в игре.',
    'Grau':
        'Серый',
    'Grau mit Rand':
        'Серый с краем',
    'Lila dunkel':
        'Тёмно-сиреневый',
    'Lila transparent':
        'Сиреневый прозрачный',
    'Lila Boden, halb durchsichtig – gilt auch im Spiel.':
        'Сиреневый пол, полупрозрачный — и в игре.',
    'Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe unsichtbar.':
        'Важно: в DBD в «Настройки → Графика» выберите режим отображения «Оконный полноэкранный». В эксклюзивном полноэкранном режиме Windows не может показать окно поверх игры — карта останется невидимой.',
    # FSC-0025: the admin helper answers with its exit code; what each means
    'Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. Die hosts-Datei ist unverändert (Code {code}).':
        'Программа и вспомогательная программа не подходят друг к другу. Закройте Fog Scout и запустите снова. Файл hosts не изменён (код {code}).',
    'Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert (Code {code}).':
        'Windows отказывает в доступе к файлу hosts (антивирус?). Он не изменён (код {code}).',
    'Die hosts-Datei wurde nicht gefunden (Code {code}).':
        'Файл hosts не найден (код {code}).',
    'Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code}).':
        'Файл hosts сейчас использует другая программа. Он не изменён (код {code}).',
    'Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert (Code {code}).':
        'Не удалось создать резервную копию файла hosts. Файл hosts не изменён (код {code}).',
    'Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code}).':
        'Ошибка до начала записи. Файл hosts не изменён (код {code}).',
    'Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code}).':
        'Резервная копия невозможна: рядом с файлом hosts находится {name}, и это не обычный файл. Файл hosts не изменён (код {code}).',
    'Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. Fog Scout hat nichts geschrieben (Code {code}).':
        'Другая программа только что изменила файл hosts. Примените ещё раз. Fog Scout ничего не записал (код {code}).',
    'Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code}).':
        'Запись прервалась. Файл hosts мог измениться частично (код {code}).',
    'Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom Virenschutz oder einem anderen Programm (Code {code}).':
        'Файл hosts был снова изменён сразу после записи, возможно, антивирусом или другой программой (код {code}).',
    'Die hosts-Datei wurde geschrieben, liess sich danach aber nicht prüfen (Code {code}).':
        'Файл hosts записан, но проверить его после этого не удалось (код {code}).',
    'Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code}).':
        'Ошибка после начала записи. Состояние файла hosts неясно (код {code}).',
    'Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert wurde, ist unklar.':
        'Не удалось установить, как завершилась вспомогательная программа. Неясно, изменён ли файл hosts.',
    'Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert wurde, ist unklar.':
        'Вспомогательная программа неожиданно завершилась (код {code}). Неясно, изменён ли файл hosts.',
    'Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.':
        'Вспомогательная программа ещё работает. Результат появится здесь, как только она закончит.',
    'Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei gesperrt.':
        'Разрешены: {names}.\n\nВсе остальные регионы серверов DBD блокируются в файле hosts Windows.',
    'Windows fragt gleich nach Administratorrechten.':
        'Windows запросит права администратора.',
    'Aufbau der Match-Daten speichern':
        'Сохранить структуру данных матчей',
    'Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das Programm zusätzlich auswerten könnte.':
        'Открывает страницу статистики, чтобы юзерскрипт один раз сохранил структуру своих данных матчей в папку загрузок: только имена и типы полей, без значений. Это показывает, какие ещё данные программа могла бы использовать.',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach „{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "Страница статистики открывается в браузере. Затем юзерскрипт (версия {n} или новее) кладёт «{file}» в папку загрузок: только имена и виды полей, которые отправляет страница — без значений, без имён, без ID. Программа этот файл не читает; вы можете передать его, чтобы решить, какие ещё поля стоит брать. Старые юзерскрипты: сначала нажмите «Установить скрипт».",
    'Gegner':
        'Противники',
    'Charakter':
        'Персонаж',
    'Begegnungen':
        'Встречи',
    'Geopfert':
        'Принесён в жертву',
    'Getötet':
        'Убит',
    'Aufgegeben':
        'Сдался',
    'Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen.':
        'Со страницы статистики: за убийцу — выжившие против вас и чем закончился их матч, за выжившего — убийца и чем закончился ваш матч. «Убит» = убит убийцей напрямую (например, мори), «Сдался» включает покинутые матчи. «Чистые ср. убийства» учитывают только матчи, в которых ни один выживший не сдался и не вышел. «Фарм» = встречи в фарм-раундах, которые «Встречи» не учитывают.',
    'Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.':
        'В этой выборке пока нет раундов с данными страницы статистики.',
    'Schnellste 4K':
        'Самый быстрый 4K',
    '{n} von {total} Runden':
        'Раунды: {n} из {total}',
    '{n} Survivor':
        'Выжившие: {n}',
    'Ø Kills ohne Aufgaben':
        'Чистые ср. убийства',
    'OBS mit DBD starten, falls es noch nicht läuft':
        'Запускать OBS вместе с DBD, если он ещё не запущен',
    'OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS запущен, но недоступен — в OBS в «Сервис → Настройки сервера WebSocket» включите сервер и проверьте порт/пароль. ({error})',
    'OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio).':
        'OBS не найден — запустите OBS сами (поиск в Program Files\\obs-studio).',
    'OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.':
        'Запустите OBS сами — Fog Scout работает от имени администратора и не запускает OBS с этими правами.',
    'OBS konnte nicht gestartet werden: {error}':
        'Не удалось запустить OBS: {error}',
    'OBS wird gestartet …':
        'Запуск OBS…',
    'OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS открыт, но недоступен — в OBS в «Сервис → Настройки сервера WebSocket» включите сервер и проверьте порт/пароль. ({error})',
    'Builds':
        'Сборки',
    'Build (4 Perks)':
        'Сборка (4 навыка)',
    'Perk':
        'Навык',
    'Add-on':
        'Улучшение',
    'Opfergabe':
        'Подношение',
    'Kraft/Item':
        'Способность/предмет',
    'ohne':
        'без',
    'Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.':
        'Результат: за убийцу Ø убийств, за выжившего доля побегов; рядом — то же в ваших раундах без этого элемента. Билды и пары навыков — от {n} раундов. Эмблемы: от 0 (нет) до 4 (радужная), максимум = {max} очков.',
    'Event-Modus':
        'Режим события',
    'keins':
        'нет',
    'Bronze':
        'Бронза',
    'Silber':
        'Серебро',
    'Gold':
        'Золото',
    'Iri':
        'Радужная',
    'Emblem':
        'Эмблема',
    'Ø Stufe':
        'Ср. уровень',
    'Punktekategorie':
        'Категория очков',
    'Ø Punkte':
        'Ср. очки',
    'voll':
        'полная',
    'Killer-Wertung: {list}':
        'Рейтинг убийц: {list}',
    "Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "В этой выборке пока нет матчей со снаряжением — страница статистики передаёт его с юзерскрипта версии 3 (Настройки → Данные матчей → Официальные данные матчей → «Установить скрипт»).",
    'Alle Modi':
        'Все режимы',
    '„{name}“ nicht mehr als Farming-Gegner':
        '«{name}» больше не партнёр по фарму',
    '„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als Farming)':
        '«{name}» как партнёр по фарму (раунды с этим персонажем считаются фармом)',
    '„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; Aufnahmen bleiben, wo sie sind).':
        '«{name}» теперь считается партнёром по фарму — раунды ({n}) считаются фармом (в том числе старые; записи остаются на месте).',
    '„{name}“ gilt nicht mehr als Farming-Gegner.':
        '«{name}» больше не считается партнёром по фарму.',
    'Gegner & Builds':
        'Противники и сборки',
    'Maps, Server & PC':
        'Карты, серверы и ПК',
    'Bloodpoints & Farming':
        'Очки крови и фарм',
    'Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen – oder Rechtsklick.':
        'Выберите запись: воспроизвести, вырезать клип, сохранить, удалить — или правый щелчок.',
    'Clip markieren: abspielen, im Editor öffnen, löschen – oder Rechtsklick.':
        'Выберите клип: воспроизвести, открыть в редакторе, удалить — или правый щелчок.',
    'Filter{count}':
        'Фильтры{count}',
    'Filter zurücksetzen':
        'Сбросить фильтры',
    'Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und „Farming ausblenden“.':
        'Все фильтры статистики обратно на «все» — период, роль, регион, убийца, карта, режим и «Скрыть фарм».',
    'Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie viele davon gerade filtern.':
        'Показать или скрыть регион, убийцу, карту, режим и «Скрыть фарм». Число показывает, сколько из них сейчас фильтрует.',
    'Noch keine Runden gespeichert':
        'Сохранённых раундов пока нет',
    'Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        'Раунд считается от баннера карты до конца раунда (от 1 минуты) и появляется здесь сам. Убийства, побеги и очки крови берутся со страницы статистики — для этого один раз настройте данные матчей.',
    'Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        'Записей пока нет — OBS записывает начиная со следующего баннера карты. Раунды появляются здесь, клипы (F8 или из редактора) — на вкладке «Клипы».',
    'Runden pro Tag – letzte {n} Tage':
        'Раунды в день — последние {n} дн.',
    '{when}: {n} Runden ({k} Killer, {s} Survivor)':
        '{when}: раунды: {n} (убийца {k}, выживший {s})',
    '1 s ab Abspielkopf':
        '1 с отсюда',
    '10 s ab Abspielkopf':
        '10 с отсюда',
    '100 % = unverändert.':
        '100 % = без изменений.',
    '3 s ab Abspielkopf':
        '3 с отсюда',
    '5 s ab Abspielkopf':
        '5 с отсюда',
    '9:16 (Hochformat)':
        '9:16 (вертикально)',
    'Alle Bilder':
        'Все изображения',
    'Alle Zeichnungen entfernen':
        'Удалить все рисунки',
    'Alles zurücksetzen':
        'Сбросить всё',
    'Anderen Ordner …':
        'Другая папка…',
    'Aufgenommen (F12)':
        'Снятые (F12)',
    'Ausschnitt':
        'Обрезка',
    'Ausschnitt {w}×{h}':
        'обрезка {w}×{h}',
    'Bearbeitet':
        'Отредактированные',
    'Bearbeitete Bilder öffnen':
        'Открыть отредактированные',
    'Bild bearbeiten – {name}':
        'Изменить изображение — {name}',
    'Bild bearbeiten …':
        'Изменить изображение…',
    'Bild gespeichert: {file}':
        'Изображение сохранено: {file}',
    'Bild im Explorer zeigen':
        'Показать изображение в проводнике',
    'Bild nicht gespeichert: {error}':
        'Изображение не сохранено: {error}',
    'Speichert …':
        'Сохранение…',
    'Bild nicht lesbar: {error}':
        'Изображение не читается: {error}',
    'Bild speichern':
        'Сохранить изображение',
    'Der Clip beginnt aus Schwarz und mit leisem Ton.':
        'Клип начинается из чёрного, звук нарастает.',
    'Der Clip endet in Schwarz, der Ton wird leiser.':
        'Клип уходит в чёрное, звук затухает.',
    'Dick':
        'Толстая',
    'Dünn':
        'Тонкая',
    'Eigener Ordner':
        'Своя папка',
    'Eigener Ordner nicht gefunden: {path}':
        'Своя папка не найдена: {path}',
    'Am Anfang einblenden':
        'Появление',
    'Am Ende ausblenden':
        'Затухание',
    'Entfernt den markierten Kasten (Entf).':
        'Удаляет выбранную область (Del).',
    'Entfernt die markierte Zeichnung (Entf).':
        'Удаляет выбранный рисунок (Del).',
    'Farbe':
        'Цвет',
    'Farbe zurücksetzen':
        'Сбросить цвет',
    'Frei':
        'Свободно',
    'Freihand':
        'От руки',
    'GIF (ohne Ton, für Chats)':
        'GIF (без звука, для чатов)',
    'GIF {h}p, {fps} Bilder/s, ohne Ton':
        'GIF {h}p, {fps} кадров/с, без звука',
    'Helligkeit':
        'Яркость',
    'Helligkeit, Kontrast und Sättigung auf 100 %.':
        'Яркость, контраст и насыщенность обратно на 100 %.',
    'Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats).':
        'Высота GIF — меньше = меньше файл (Discord, чаты).',
    'Im Bild einen Bereich aufziehen, der unkenntlich wird – Namen, Chat, Freundesliste. Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen.':
        'Выделите на изображении область, которая станет нечитаемой — имена, чат, список друзей. Области можно перемещать и менять их размер, потянув за край.',
    'Im Bild ziehen (Text: klicken). Eine Zeichnung anklicken markiert sie, ziehen verschiebt sie, am gestrichelten Rand ziehen ändert die Grösse, Entf löscht sie.':
        'Рисуйте на изображении (текст: щелчок). Щелчок по рисунку выбирает его, перетаскивание перемещает, за пунктирный край меняется размер, Del удаляет.',
    'Immer':
        'Всегда',
    'In Zwischenablage':
        'В буфер обмена',
    'In die Zwischenablage kopiert – in Discord mit Strg+V einfügen.':
        'Скопировано в буфер обмена — вставьте в Discord через Ctrl+V.',
    'Ohne schwarze Ränder':
        'Без чёрных полос',
    'Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das Spielbild, „Kein Ausschnitt“ das ganze Bild.':
        'У записи есть чёрные полосы: «Без чёрных полос» сохраняет только картинку игры, «Без обрезки» — всё изображение.',
    'Kein Ausschnitt':
        'Без обрезки',
    'Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, oder Steam speichert woanders („Anderen Ordner …“).':
        'Папка скриншотов Steam для DBD не найдена — скриншотов F12 ещё нет, или Steam сохраняет их в другое место («Другая папка…»).',
    'Kontrast':
        'Контраст',
    'Kopiert das bearbeitete Bild – in Discord mit Strg+V einfügen (Strg+C).':
        'Копирует отредактированное изображение — вставьте в Discord через Ctrl+V (Ctrl+C).',
    'Kreis':
        'Эллипс',
    'Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen':
        'Пробел — воспр. · ←/→ 1 с · Shift 5 с · Ctrl 1 кадр · I/O начало/конец · A часть · M метка · Home/End начало/конец · Del удаляет область/рисунок · Esc закрыть',
    'Letzten Schritt zurücknehmen (Strg+Z).':
        'Отменить последний шаг (Ctrl+Z).',
    'Linie':
        'Линия',
    'Links und rechts tauschen.':
        'Поменять местами лево и право.',
    'Mittel':
        'Средняя',
    'Oben und unten tauschen.':
        'Поменять местами верх и низ.',
    'Ordner mit deinen Screenshots':
        'Папка с вашими скриншотами',
    'Ordner nicht anlegbar: {error}':
        'Не удаётся создать папку: {error}',
    'PNG: verlustfrei · JPG: kleinere Datei.':
        'PNG: без потерь · JPG: файл меньше.',
    'Pfeil':
        'Стрелка',
    'Rahmen':
        'Прямоугольник',
    'Rahmen bearbeiten':
        'Изменить рамку',
    'Rahmen im Bild ziehen, verschieben, an den Ecken ändern.':
        'Растяните рамку на изображении, перемещайте её, меняйте за углы.',
    'Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        'Перемещайте рамку в предпросмотре или тяните её углы, чтобы увеличить/уменьшить. Нажмите снова, чтобы завершить инструмент.',
    'Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen.':
        'Вырезает область из изображения — 9:16 для YouTube Shorts и TikTok, 1:1 для Instagram. Перемещайте рамку в предпросмотре и тяните её углы.',
    'Screenshots':
        'Скриншоты',
    'Sehr dick':
        'Очень толстая',
    'Seitenverhältnis des Ausschnitts; den Rahmen im Bild verschieben und an den Ecken ziehen.':
        'Соотношение сторон обрезки; перемещайте рамку на изображении и тяните её углы.',
    'Speichert eine bearbeitete Kopie in Fog Scouts Ordner – das Original (z. B. im Screenshot-Ordner von Steam) bleibt unverändert (Strg+S).':
        'Сохраняет отредактированную копию в папке Fog Scout — оригинал (например, в папке скриншотов Steam) остаётся как есть (Ctrl+S).',
    'Steam (F12)':
        'Steam (F12)',
    'Steam-Ordner verwenden':
        'Использовать папку Steam',
    'Strg+Z rückgängig · Strg+Y wiederholen · Strg+C kopieren · Strg+S speichern · Entf Markiertes löschen · Esc schliessen':
        'Ctrl+Z отменить · Ctrl+Y повторить · Ctrl+C копировать · Ctrl+S сохранить · Del удаляет выбранное · Esc закрыть',
    'Strichstärke bzw. Textgrösse.':
        'Толщина линии или размер текста.',
    'Sättigung':
        'Насыщенность',
    'Tempo':
        'Темп',
    'Text':
        'Текст',
    'Text für das Text-Werkzeug':
        'Текст для инструмента «Текст»',
    'Um 90° gegen den Uhrzeigersinn drehen.':
        'Повернуть на 90° против часовой стрелки.',
    'Um 90° im Uhrzeigersinn drehen.':
        'Повернуть на 90° по часовой стрелке.',
    'Verwirft alle Änderungen – das Original bleibt ohnehin unverändert.':
        'Отбрасывает все изменения — оригинал в любом случае остаётся как есть.',
    'Wie der Bereich unkenntlich wird.':
        'Как область делается нечитаемой.',
    'Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des Abspielkopfs. Gilt für neue und für die markierte Zeichnung.':
        'Как долго рисунок виден в клипе — начиная с позиции воспроизведения. Для новых рисунков и выбранного.',
    'Zeichnen':
        'Рисовать',
    'Zeichnung entfernen':
        'Удалить рисунок',
    'Zeigt das zuletzt gespeicherte Bild im Explorer.':
        'Показывает последнее сохранённое изображение в проводнике.',
    'Zurückgenommenen Schritt wiederholen (Strg+Y).':
        'Повторить отменённый шаг (Ctrl+Y).',
    'Zuschneiden':
        'Обрезать',
    'neu kodiert (wie „Genau“)':
        'перекодировано (как «Точно»)',
    'normal':
        'обычный',
    '{n} Abschnitt(e), {length} s':
        'Частей: {n}, {length} с',
    '{w} × {h} Pixel · Original bleibt unverändert':
        '{w} × {h} пикселей · оригинал остаётся как есть',
    '↶ Rückgängig':
        '↶ Отменить',
    '↷ Wiederholen':
        '↷ Повторить',
    '⇅ Kippen':
        '⇅ Отразить',
    '⇆ Spiegeln':
        '⇆ Зеркально',
    '⟲ Links drehen':
        '⟲ Повернуть влево',
    '⟳ Rechts drehen':
        '⟳ Повернуть вправо',
    'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.':
        'Открывает выбранное изображение в редакторе изображений: обрезка, поворот, стрелки и текст, цензура, цвет — сохраняется копия, оригинал остаётся.',
    'Zeigt die Bilddatei im Explorer.':
        'Показывает файл изображения в проводнике.',
    'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).':
        'Открывает папку с отредактированными изображениями (Screenshots рядом с записями или Изображения/Fog Scout).',
    'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.':
        'Показывать изображения из своей папки — например, если Steam сохраняет несжатые скриншоты в другую папку.',
    'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).':
        'Снова показывать скриншоты из папки DBD в Steam (F12 в игре).',
    'Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im Explorer zeigen – Doppelklick öffnet den Editor.':
        'Щёлкните изображение: изменить (обрезать, рисовать, зацензурить), показать в проводнике — двойной щелчок открывает редактор.',
    'F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen.':
        'F12 в игре — клавиша скриншотов Steam; программа только читает папку Steam. Отредактированные изображения — копии в папке «Screenshots» рядом с записями.',
    '1 Bild':
        '1 изображение',
    '{n} Bilder':
        'Изображения: {n}',
    '★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden':
        '★ сохраняется (никогда не удаляется) · ⚑ метки (F8 в раунде) · ▶ на YouTube · правый щелчок по заголовкам: показать/скрыть столбцы',
    'Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat':
        'Клипы из редактора, мгновенные клипы (F8) и кадры с их раундом · ▶ на YouTube · удаляются только файлы, созданные самой программой',
    'Status':
        'Статус',
    'Schnell (ohne Neukodieren)':
        'Быстро (без перекодирования)',
    'Genau (neu kodiert)':
        'Точно (с перекодированием)',
    'Für Discord (Zielgrösse)':
        'Для Discord (целевой размер)',
    'GIF (ohne Ton)':
        'GIF (без звука)',
    'Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als Video speichern.':
        'GIF длится не более {limit} с, этот клип — {seconds} с: сократите его или сохраните как видео.',
    'eine Aufnahme wurde inzwischen ersetzt': 'одна из записей за это время была заменена',
    'beim Beenden abgebrochen':
        'остановлено при выходе из программы',
    'Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Обновление заблокировано: клип ещё сохраняется. Потом снова нажмите «Обновить и перезапустить».',
    '(gerade {n})':
        '(сейчас {n})',
    'Aufnahme gestartet':
        'Запись начата',
    'Aufnahme läuft weiter':
        'Запись возобновлена',
    'Aufnahme läuft weiter.':
        'Запись возобновлена.',
    'Aufnahme pausieren/weiter':
        'Пауза/продолжение записи',
    'Aufnahme pausiert':
        'Запись на паузе',
    'Aufnahme pausiert.':
        'Запись на паузе.',
    'Aufnahme starten':
        'Начать запись',
    'Aufnahme starten/stoppen':
        'Начать/остановить запись',
    'Aufnahme stoppen':
        'Остановить запись',
    'Aufnahme von Hand gestartet.':
        'Запись начата вручную.',
    'Aufnahme wird beendet …':
        'Остановка записи…',
    'Aufnahme-Laufwerk fast voll – Aufnahme beendet':
        'Диск для записей почти заполнен — запись остановлена',
    'Aufnahme-Laufwerk fast voll – nichts gestartet':
        'Диск для записей почти заполнен — ничего не запущено',
    'Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet':
        'Диск для записей не подключён — ничего не запущено',
    'Aufnahmen sind aus.':
        'Записи выключены.',
    'Ausgewogen':
        'Сбалансированно',
    'Automatisch':
        'Автоматически',
    'Bereit':
        'Готово',
    'Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert.':
        'Высота изображения клипа — если меньше записи, изображение уменьшается, но никогда не увеличивается.',
    'CPU (x264/x265)':
        'CPU (x264/x265)',
    'Clip speichern (F8)':
        'Сохранить клип (F8)',
    "Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s – in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.":
        'Мгновенный клип (F8) задан на {clip} с, но буфер повтора OBS хранит только {buf} с — в OBS: Настройки → Вывод → Буфер повтора → Максимальное время повтора.',
    'Die Datei erscheint im Tab Aufnahmen':
        'Файл появится на вкладке «Записи»',
    'Es läuft schon eine Aufnahme':
        'Запись уже идёт',
    'H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel kleiner, braucht aber einen neueren Player.':
        'H.264 воспроизводится везде; HEVC (H.265) примерно на треть меньше при том же качестве, но нужен более новый плеер.',
    'Hoch':
        'Высокое',
    'Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen.':
        'Папка записей не выбрана — «Настройки → Записи».',
    'Keine Aufnahme':
        'Нет записи',
    'Keine Aufnahme läuft':
        'Запись не идёт',
    'Keine Aufnahme läuft.':
        'Запись не идёт.',
    'Kodiere {file} … ({how}, dauert etwas)':
        'Кодирование {file}… ({how}, занимает время)',
    'Kodierung':
        'Кодирование',
    'Marke setzen':
        'Поставить метку',
    'Nimmt auf':
        'Идёт запись',
    'Nimmt auf (von Hand gestartet)':
        'Идёт запись (начата вручную)',
    'Nimmt die Runde in der laufenden Aufnahme auf':
        'Запись раунда внутри идущей записи',
    'OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder Auflösung senken.':
        'OBS пропускает кадры ({n} из {total}, кодировщик перегружен) — понизьте предустановку или разрешение в OBS.',
    'OBS nicht erreichbar':
        'OBS недоступен',
    'OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → Verbindungen → OBS → Verbindung testen). {why}':
        'Запустите OBS, включите его сервер WebSocket, проверьте порт/пароль (Настройки → Подключения → OBS → Проверить подключение). {why}',
    'OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).':
        'OBS теряет кадры при рендеринге ({n} из {total}, видеокарта занята).',
    'Pause':
        'Пауза',
    'Pausiert':
        'На паузе',
    'Schnell':
        'Быстро',
    'Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. Hoch: grösser, nahe am Original.':
        'Быстро: меньше и быстрее, заметно мягче. Сбалансированно: как раньше. Высокое: больше, близко к оригиналу.',
    'Stoppen mit demselben Hotkey oder im Tab Aufnahmen':
        'Остановить — той же горячей клавишей или на вкладке «Записи»',
    'Warte auf OBS …':
        'Ожидание OBS…',
    'Wie aufgenommen':
        'Как записано',
    'Wiederholungspuffer aus':
        'Буфер повтора выключен',
    'Wiederholungspuffer in OBS nicht aktiviert':
        'Буфер повтора в OBS не включён',
    'Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; „Automatisch“ nimmt die erste, die geht.':
        'Чем кодируется клип: видеокарта (NVENC, AMF, Quick Sync — только если ffmpeg действительно может её здесь использовать) почти не нагружает процессор; «Автоматически» берёт первый работающий вариант.',
    'letzter Clip {file} (vor {age})':
        'последний клип {file} ({age} назад)',
    'Fortsetzen':
        'Продолжить',
    'von Hand gestartet':
        'начата вручную',
    'von OBS selbst gestartet':
        'начата в самом OBS',
    'Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den Aufnahmeordner.':
        'Сразу останавливает идущую запись (раунд без хвоста) и кладёт её в папку записей.',
    'Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken bleiben an ihrer Stelle.':
        'Ставит идущую запись на паузу; «Продолжить» продолжает её в том же файле. Метки сохраняют своё место.',
    'Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. Ohne Sofort-Clip.':
        'Отмечает этот момент в идущей записи (⚑) — редактор клипов потом переходит туда. Без мгновенного клипа.',
    'Setzt die pausierte Aufnahme fort.':
        'Продолжает приостановленную запись.',
    'Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.':
        'Сразу начинает запись вручную — и вне раунда. Она идёт, пока вы её не остановите или не закроется DBD; баннер карты даёт ей имя. Горячая клавиша настраивается.',
    'Wie F8: speichert die letzten Sekunden als Sofort-Clip (Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.':
        'Как F8: сохраняет последние секунды как мгновенный клип (длительность — в «Настройки → Записи») и ставит метку, если идёт запись.',
    '1 Eintrag':
        '1 запись',
    '{n} Einträge':
        'Записи: {n}',
    '5 Sekunden vor (Shift+→).':
        '5 секунд вперёд (Shift+→).',
    '5 Sekunden zurück (Shift+←).':
        '5 секунд назад (Shift+←).',
    'Auf der Zeitleiste öffnen':
        'Открыть на шкале времени',
    'Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s':
        'Запись {start} – {end} · на шкале времени с {at} · {length} с',
    'Bibliothek':
        'Библиотека',
    'Bibliothek ein-/ausblenden.':
        'Показать/скрыть библиотеку.',
    'Clip entfernt – die Aufnahme bleibt, wie sie ist.':
        'Клип удалён — запись остаётся как есть.',
    'Clip geteilt – jetzt {n} Clips.':
        'Клип разрезан — теперь клипов: {n}.',
    'Clip {n} von {total}':
        'Клип {n} из {total}',
    'Den ganzen Schnitt einpassen (Strg+0).':
        'Вместить весь монтаж (Ctrl+0).',
    'Der Clip unter dem Abspielkopf beginnt hier (Taste I).':
        'Клип под позицией воспроизведения начинается здесь (клавиша I).',
    'Der Clip unter dem Abspielkopf endet hier (Taste O).':
        'Клип под позицией воспроизведения заканчивается здесь (клавиша O).',
    'Diese Aufnahme ist schon auf der Zeitleiste.':
        'Эта запись уже на шкале времени.',
    'Ein Bild vor (Strg+→); → eine Sekunde.':
        'На кадр вперёд (Ctrl+→); → на секунду.',
    'Ein Bild zurück (Strg+←); ← eine Sekunde.':
        'На кадр назад (Ctrl+←); ← на секунду.',
    'Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt.':
        'Удаляет выбранный клип со шкалы времени (Del) — запись остаётся.',
    'Exportieren':
        'Экспорт',
    'Fog Scout · Editor':
        'Fog Scout · Редактор',
    'Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze.':
        'Здесь нечего разрезать — позиция воспроизведения на краю клипа.',
    'Hier teilen':
        'Разрезать здесь',
    'Inspector ein-/ausblenden.':
        'Показать/скрыть инспектор.',
    'Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        'Записей нет — записи OBS и клипы появляются здесь, «Импорт» добавляет другой видеофайл.',
    'Keine Clips auf der Zeitleiste.':
        'На шкале времени нет клипов.',
    'Kürzeste zuerst':
        'Сначала короткие',
    'Lautstärke der Vorschau (nicht des Clips).':
        'Громкость предпросмотра (не клипа).',
    '? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export':
        '? все сочетания · Пробел воспр. · ←/→ 1 с · Shift 5 с · Ctrl или ,/. 1 кадр · ↑/↓ стык · I/O клип начинается/заканчивается здесь · S разрезать · Del удалить · Ctrl+Z/Y отменить/повторить · F полный экран · Ctrl+S проект · Ctrl+E экспорт',
    'Längste zuerst':
        'Сначала длинные',
    'Löschen':
        'Удалить',
    'Name A–Z':
        'Имя А–Я',
    'Name des Projekts – auch der Name des exportierten Clips.':
        'Название проекта — оно же имя экспортированного клипа.',
    'Neueste zuerst':
        'Сначала новые',
    'Pause (Leertaste)':
        'Пауза (пробел)',
    'Projekt':
        'Проект',
    'Projekt geladen: {name}':
        'Проект загружен: {name}',
    'Projekt gespeichert: {file}':
        'Проект сохранён: {file}',
    'Rückgängig (Strg+Z).':
        'Отменить (Ctrl+Z).',
    'Rückgängig.':
        'Отменено.',
    'Sichtbar':
        'Видимость',
    'Sortierung der Bibliothek.':
        'Порядок библиотеки.',
    'Spielt den ganzen Schnitt von vorn ab und springt danach zurück.':
        'Воспроизводит весь монтаж с начала и затем возвращается назад.',
    'Standbild am Abspielkopf als PNG neben den Clips speichern.':
        'Сохранить кадр на позиции воспроизведения как PNG рядом с клипами.',
    'Stärke':
        'Толщина',
    'Teilen':
        'Разрезать',
    'Teilt den Clip unter dem Abspielkopf in zwei (Taste S).':
        'Разрезает клип под позицией воспроизведения на два (клавиша S).',
    'Ton der Vorschau an/aus (Windows).':
        'Звук предпросмотра вкл./выкл. (Windows).',
    'Videodatei importieren':
        'Импорт видеофайла',
    'Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie eine Aufnahme öffnen.':
        'Импортировать видеофайл — он появится в библиотеке и открывается как запись.',
    'Videos':
        'Видео',
    'Vollbild – nur die Vorschau (F, Esc beendet).':
        'Полный экран — только окно просмотра (F, Esc завершает).',
    'Wiederholen (Strg+Y).':
        'Повторить (Ctrl+Y).',
    'Wiederholt.':
        'Повторено.',
    'Zeitleiste':
        'Шкала времени',
    'Zeitleiste ein-/ausblenden.':
        'Показать/скрыть шкалу времени.',
    'Zeitleiste einpassen':
        'Вместить шкалу',
    'Zeitleiste herauszoomen (−, Strg+Mausrad).':
        'Уменьшить масштаб шкалы времени (−, Ctrl+колесо).',
    'Zeitleiste hineinzoomen (+, Strg+Mausrad).':
        'Увеличить масштаб шкалы времени (+, Ctrl+колесо).',
    'Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit.':
        'Замедление или ускорение для выбранного клипа. Звук следует за ним.',
    'Zum Anfang (Pos1).':
        'В начало (Home).',
    'Zum Ende (Ende).':
        'В конец (End).',
    '{at} liegt in keinem Clip der Zeitleiste.':
        '{at} не попадает ни в один клип шкалы времени.',
    '{n} Clip(s) · {length} s':
        'Клипов: {n} · {length} с',
    'Älteste zuerst':
        'Сначала старые',
    'Öffnen aus der Bibliothek ist hier nicht verfügbar.':
        'Открытие из библиотеки здесь недоступно.',
    'Fehler in {step} – siehe Log.':
        'Ошибка в {step} — см. журнал.',
    'Strg+{n}':
        'Ctrl+{n}',
    'Tastenkürzel':
        'Сочетания клавиш',
    'Schliessen (? oder Esc)':
        'Закрыть (? или Esc)',
    'Wiedergabe':
        'Воспроизведение',
    'Werkzeuge':
        'Инструменты',
    'Leertaste':
        'Пробел',
    'Abspielen / Anhalten':
        'Воспроизведение / пауза',
    '1 Sekunde zurück / vor':
        'На 1 секунду назад / вперёд',
    'Shift+← / →':
        'Shift+← / →',
    '5 Sekunden zurück / vor':
        'На 5 секунд назад / вперёд',
    'Strg+← / →  ·  , / .':
        'Ctrl+← / →  ·  , / .',
    '1 Bild zurück / vor':
        'На 1 кадр назад / вперёд',
    'Pos1 / Ende':
        'Home / End',
    'Zum Anfang / zum Schluss':
        'В начало / в конец',
    'Zur nächsten Marke':
        'К следующей метке',
    'Untertitel {a}–{b}.':
        'Субтитр {a}–{b}.',
    '{file} wartet – {n} Export(e) davor.':
        '{file} ждёт — перед ним экспортов: {n}.',
    'Kodiere {file} …':
        'Кодирование {file}…',
    'Titel & Vorschaubild':
        'Заголовок и миниатюра',
    '{ki} fragt: {question}':
        '{ki} спрашивает: {question}',
    'Deine Antwort …':
        'Ваш ответ…',
    'Name der Vorlage':
        'Название шаблона',
    'Als Vorlage speichern':
        'Сохранить как шаблон',
    'Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen.':
        'Сохраняет только что выполненные шаги (без областей цензуры) как шаблон — время от начала или от конца, чтобы они подходили и к другим длительностям.',
    'Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, kostenlos; erst „Übernehmen“ ändert den Schnitt.':
        'Предлагает шаги шаблона для этого монтажа — без {ki}, бесплатно; монтаж меняет только «Применить».',
    'Vorlage löschen':
        'Удалить шаблон',
    'Entfernt die gewählte Vorlage.':
        'Удаляет выбранный шаблон.',
    'Bitte einen Namen für die Vorlage eingeben.':
        'Введите название шаблона.',
    'Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu).':
        'Нет ничего, что годится для шаблона (области цензуры в него не входят).',
    'Vorlage „{name}“ gespeichert.':
        'Шаблон «{name}» сохранён.',
    'Vorlage „{name}“':
        'Шаблон «{name}»',
    'Vorlage „{name}“ gelöscht.':
        'Шаблон «{name}» удалён.',
    'Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts wird hochgeladen.':
        'Отправляет {ki} те же восемь кадров, что и «Проверить экспорт»; {ki} выбирает лучшую миниатюру и предлагает заголовок. Заголовок вы берёте сами, миниатюра только сохраняется как изображение в «Clips» — ничего не загружается.',
    '{ki} sucht unter {n} Standbildern ein Vorschaubild …':
        '{ki} выбирает миниатюру среди кадров ({n})…',
    'Als Short-Titel: „{title}“':
        'Как заголовок Short: «{title}»',
    'Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für YouTube kopierst du ihn selbst.':
        'Берёт заголовок как заголовок Short (один шаг отмены). Для YouTube скопируйте его сами.',
    'Vorschaubild bei {at} speichern':
        'Сохранить миниатюру в {at}',
    'Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im Export, mit dem Titel. Hochgeladen wird nichts.':
        'Сохраняет этот кадр в полном размере как PNG в «Clips» — с цензурой, как в экспорте, и с заголовком. Ничего не загружается.',
    'Short-Titel übernommen.':
        'Заголовок Short принят.',
    'Vorschaubild':
        'Миниатюра',
    'Export prüfen':
        'Проверить экспорт',
    'Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf einen Fund springt hin und schlägt einen Zensurkasten vor.':
        'Отправляет {ki} восемь кадров готового монтажа (обрезанных как в экспорте, с применённой цензурой); {ki} сообщает о ещё читаемых именах или чате и обо всём прочем, чем не стоит так делиться. Щелчок по находке переходит туда и предлагает область цензуры.',
    '{ki} prüft {n} Standbilder des fertigen Schnitts …':
        '{ki} проверяет кадры готового монтажа ({n})…',
    '{n} von {m} Standbildern geprüft.':
        'Проверено кадров: {n} из {m}.',
    '{ki} hat nichts gefunden, das so nicht geteilt werden sollte.':
        '{ki} не нашёл ничего, чем не стоит так делиться.',
    'Springt hin und schlägt einen Zensurkasten für diese Stelle vor.':
        'Переходит туда и предлагает область цензуры для этого места.',
    'Springt hin.':
        'Переходит туда.',
    'Vorschlag bei {at} – „Übernehmen“ verdeckt die Stelle.':
        'Предложение в {at} — «Применить» скрывает это место.',
    'Name lesbar':
        'Читается имя',
    'Chat lesbar':
        'Читается чат',
    'Auffällig':
        'Бросается в глаза',
    'Text finden':
        'Найти текст',
    'Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert.':
        'Ищет текст (имена, чат) на изображении в позиции воспроизведения — на этом ПК, ничего не отправляется. Находки появляются пронумерованными.',
    'Vorschläge übernehmen':
        'Принять предложения',
    'Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum Rückgängigmachen).':
        'Превращает пронумерованные находки в области цензуры (один шаг отмены).',
    'Vorschläge verwerfen':
        'Отбросить предложения',
    '{ki}: nur Namen':
        '{ki}: только имена',
    'Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die Namen oder Chat zeigen – die übrigen Vorschläge fallen weg.':
        'Отправляет {ki} кадр (зацензуренные области остаются зацензуренными) с пронумерованными находками; {ki} называет только номера, на которых имена или чат — остальные предложения убираются.',
    'Die Texterkennung ist in dieser Installation nicht vorhanden.':
        'Распознавание текста недоступно в этой установке.',
    'Suche Text im Bild …':
        'Поиск текста на изображении…',
    'Das Bild liess sich nicht nach Text durchsuchen.':
        'Не удалось найти текст на изображении.',
    'Kein Text gefunden, der nicht schon verdeckt ist.':
        'Не найдено текста, который ещё не скрыт.',
    '{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.':
        'Найдено мест с текстом: {n} — «Применить» скрывает их.',
    '{n} Kästen gesetzt.':
        'Поставлено областей: {n}.',
    '{ki} sieht sich {n} Fundstellen an …':
        '{ki} смотрит находки ({n})…',
    '{ki} hält keine Fundstelle für einen Namen oder Chat.':
        '{ki} считает, что ни одна находка не является именем или чатом.',
    '{n} Fundstellen zeigen laut {ki} Namen oder Chat.':
        'По словам {ki}, находок с именами или чатом: {n}.',
    'Kasten ab hier':
        'Область отсюда',
    'Kasten bis hier':
        'Область до сюда',
    'Kasten immer':
        'Область всегда',
    'Gilt ab hier':
        'Действует отсюда',
    'Gilt bis hier':
        'Действует до сюда',
    'Gilt immer':
        'Действует всегда',
    'Datei …':
        'Файл …',
    'Wie unter „Format und Qualität“ eingestellt: {format}':
        'Как задано в разделе «Формат и качество»: {format}',
    'zu lang (höchstens {limit} min)':
        'слишком длинный (не более {limit} мин)',
    'Schnell teilen':
        'Быстро поделиться',
    'Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor.':
        'Скрыть имена, выбрать звук и экспортировать отрезок прямо здесь – без большого редактора.',
    'Namen zensieren':
        'Скрыть имена',
    'Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.':
        'Закрывает области в клипе. Если их ещё нет, одна ставится на имена выживших внизу слева. На изображении: перетаскивание двигает, если потянуть за край, меняется размер, Del удаляет.',
    'Aus = der Clip hat keinen Ton.':
        'Выкл. = клип без звука.',
    '„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads.':
        '«Скрыть имена» включено, но в этом клипе нет ни одной области. Ничего не экспортировано. «Экспортировать без скрытия» выключает эту функцию, в том числе для загрузок на YouTube.',
    'Kasten auf die Namen setzen':
        'Поставить область на имена',
    'Ohne Zensur exportieren':
        'Экспортировать без скрытия',
    'Ton beim Abspielen':
        'Звук при воспроизведении',
    'Ton der Aufnahme':
        'Звук записи',
    'Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) werden danach hochgeladen. Exporte für Discord und GIFs nicht.':
        'Загрузка на YouTube включена: экспорт для YouTube, как Short или как файл («Быстро», «Точно») затем загружается. Экспорт для Discord и GIF – нет.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.':
        'Для чего клип? Выбор задаёт формат и размер.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts.':
        'Для чего клип? Выбор задаёт формат и размер. Программа ничего не отправляет.',
    'Exportieren wie zuletzt':
        'Экспорт как в прошлый раз',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen.':
        'Для чего клип? Выбор задаёт формат и размер. Ctrl+E берёт последний выбор. Клип попадает в папку «Clips» рядом с записями.',
    'Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem Format, das hier eingestellt ist.':
        'Записывает монтаж как клип в папку «Clips» рядом с записями — в формате, заданном здесь.',
    'Kodiere {file} … {n} %':
        'Кодирование {file} … {n} %',
    'Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.':
        'Скопировано: {file} ({mb} МБ) — вставьте в чат через Ctrl+V. Буфер обмена перезаписан.',
    'Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.':
        'Сохранено: {file} ({mb} МБ) — не скопировано, буфер обмена занят.',
    'geteilt':
        'отправлен',
    'Geteilte ausblenden':
        'Скрыть отправленные',
    'An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das Schild „geteilt“ und bleiben im Ordner „Clips“.':
        'Вкл.: клипы, экспортированные редактором для Discord, не показываются в списке. На них метка «отправлен», файлы остаются в папке «Clips».',
    'vom letzten Mal':
        'с прошлого раза',
    "Nur in diesem Clip löschen": "Удалить только в этом клипе",
    "Entfernen, auch für die nächsten Clips.": "Убрать, в том числе для следующих клипов.",
    'Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. Einmal verschoben gilt er für jedes Bildformat.':
        'Сохранённая область осталась от прежней версии — проверьте, на месте ли она здесь. После перемещения она подойдёт для любого формата кадра.',
    'Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da.':
        'Область убрана только в этом клипе — в следующем она появится снова.',
    "Kasten entfernt, auch für die nächsten Clips.": "Область убрана, в том числе для следующих клипов.",
    'Art (alle Kästen)':
        'Вид (все области)',
    'Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein Name erst später erscheint.':
        'Выбранная область действует только с изображения в позиции воспроизведения — например, если имя появляется только позже.',
    'Der markierte Kasten gilt nur bis zum Bild am Abspielkopf.':
        'Выбранная область действует только до изображения в позиции воспроизведения.',
    'Der markierte Kasten gilt wieder für die ganze Aufnahme.':
        'Выбранная область снова действует для всей записи.',
    'Kasten {n} gilt von {a} bis {b} der Aufnahme.':
        'Область {n} действует с {a} по {b} записи.',
    'Kasten {n} gilt für die ganze Aufnahme.':
        'Область {n} действует для всей записи.',
    'Am Anfang der Aufnahme gibt es kein „bis hier“.':
        'В начале записи нет «до сюда».',
    '{n} davon nur zeitweise.':
        'Из них только на время: {n}.',
    'Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4':
        'Назад / стоп / воспроизведение — ещё раз L: ×2, ×4',
    'Vollbild an / aus':
        'Полный экран вкл./выкл.',
    'Clip beginnt / endet am Abspielkopf':
        'Клип начинается / заканчивается на позиции воспроизведения',
    'S oder Strg+B':
        'S или Ctrl+B',
    'Clip am Abspielkopf teilen':
        'Разрезать клип на позиции воспроизведения',
    'Entf':
        'Del',
    "Markierten Clip oder Bereich löschen": "Удалить отмеченный клип или диапазон",
    'Hinein- / herauszoomen':
        'Приблизить / отдалить',
    'Strg+0':
        'Ctrl+0',
    'Ganze Zeitleiste zeigen':
        'Показать всю шкалу времени',
    'Auswählen':
        'Выбор',
    'Bildausschnitt':
        'Обрезка',
    'Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie':
        'Отменить, выйти из инструмента или снять выделение — никогда не закрывает',
    'Strg+W':
        'Ctrl+W',
    'Editor schliessen':
        'Закрыть редактор',
    'Abgebrochen.':
        'Отменено.',
    'Esc schliesst den Editor nicht – schliessen mit × oder Strg+W.':
        'Esc не закрывает редактор — закройте его через × или Ctrl+W.',
    'Strg+Z / Strg+Y':
        'Ctrl+Z / Ctrl+Y',
    'Rückgängig / Wiederholen':
        'Отменить / повторить',
    'Strg+S':
        'Ctrl+S',
    'Projekt speichern':
        'Сохранить проект',
    'Strg+E':
        'Ctrl+E',
    'Diese Übersicht ein / aus':
        'Этот обзор вкл./выкл.',
    'In der Statistik zeigen':
        'Показать в статистике',
    'Aufnahme dieser Runde öffnen':
        'Открыть запись этого раунда',
    'Runde markieren: Rolle, Farming, Killer oder Map korrigieren, löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme.':
        'Выберите раунд: исправить роль, фарм, убийцу или карту, удалить — или правый щелчок. Двойной щелчок показывает запись.',
    'OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben.':
        'Пароль OBS не удаётся прочитать на этом ПК/в этой учётной записи — введите его снова.',
    'Als neues Projekt speichern':
        'Сохранить как новый проект',
    'Autosave aus':
        'Автосохранение выкл.',
    'Bereich übernehmen':
        'Взять диапазон',
    'Bereich übernommen – Strg+Z stellt das Projekt wieder her.':
        'Диапазон взят — Ctrl+Z возвращает проект.',
    'Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. Deine Fassung liegt unter Sicherungen und lokal.':
        'Проект был изменён вне Fog Scout или существует дважды. Ваша версия сохранена в Sicherungen и локально.',
    'Die Aufnahme konnte nicht geprüft werden.':
        'Не удалось проверить запись.',
    'Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz herunterladen.':
        'Запись есть только в облаке — для проверки пришлось бы скачать её целиком.',
    'Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt ist anders). Es wurde nicht geladen.':
        'Запись не совпадает с сохранённым проектом (у неё другое содержимое). Она не загружена.',
    'Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt.':
        'Клипы проекта не читаются — показан клип по умолчанию.',
    'Die Projektdatei ist unlesbar und wurde nicht geladen.':
        'Файл проекта не читается и не загружен.',
    'Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist lokal gesichert.':
        'Файл проекта удалён или перемещён вне Fog Scout. Ваше состояние сохранено локально.',
    'Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.':
        'Файл проекта переименован. Ваше состояние сохранено локально.',
    'Dieses Projekt ist schon in einem anderen Fenster offen – hier wird nichts gespeichert.':
        'Этот проект уже открыт в другом окне — здесь ничего не сохраняется.',
    'Editor-Projekte automatisch speichern':
        'Автоматически сохранять проекты редактора',
    'Editor-Projekte nicht gesichert':
        'Проекты редактора не сохранены',
    'Editor-Projekte werden noch gesichert …':
        'Проекты редактора ещё сохраняются…',
    'Editor: automatisches Speichern an.':
        'Редактор: автосохранение включено.',
    'Editor: automatisches Speichern aus – Strg+S speichert das Projekt.':
        'Редактор: автосохранение выключено — Ctrl+S сохраняет проект.',
    'Eine wählen …':
        'Выберите…',
    'Erneut prüfen':
        'Проверить снова',
    'Es gibt ein Projekt zu einer gleichnamigen, aber veränderten Aufnahme.':
        'Есть проект для записи с тем же именем, которая изменилась.',
    "In diesem Bild ist kein Kasten zu sehen.": "На этом кадре не видно ни одной области.",
    "Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt ihn.": "Этот монтаж изменён (клипов: {n}). Если взять диапазон из предпросмотра ({a}–{b}), он будет заменён.",
    "Schnitt behalten": "Оставить монтаж",
    'Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt seine Clips.':
        'У этой записи есть сохранённый проект (клипов: {n}). Если взять диапазон из предпросмотра ({a}–{b}), он заменит его клипы.',
    'Gespeichertes Projekt gefunden – die Aufnahme wird geprüft.':
        'Найден сохранённый проект — запись проверяется.',
    'Kein Projekt':
        'Нет проекта',
    'Kein Projekt – Strg+S legt ein neues an.':
        'Нет проекта — Ctrl+S создаёт новый.',
    'Keine öffnen':
        'Не открывать',
    'Laden':
        'Загрузить',
    'Lokal gesicherter Stand eines fehlenden Projekts gefunden.':
        'Найдено локально сохранённое состояние отсутствующего проекта.',
    'Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen gehen dann verloren.':
        'Как минимум одно состояние редактора не сохранено ни в проекте, ни локально (сохранение зависло или папка недоступна). Всё равно выйти? Несохранённые изменения тогда будут потеряны.',
    'Neu beginnen':
        'Начать заново',
    'Neuerer Stand aus der lokalen Rettungskopie geladen.':
        'Загружено более новое состояние из локальной резервной копии.',
    'Neues Projekt':
        'Новый проект',
    'Nicht laden':
        'Не загружать',
    'Nicht schliessen':
        'Не закрывать',
    'Nicht wiederherstellen':
        'Не восстанавливать',
    'Nichts tun':
        'Ничего не делать',
    'Ohne Prüfung laden':
        'Загрузить без проверки',
    'Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, gleiche Grösse).':
        'Найден проект из Fog Scout 1.17 или старше (то же имя, тот же размер).',
    'Projekt aus neuerer Version – wird nicht überschrieben':
        'Проект из более новой версии — не перезаписан',
    'Projekt behalten':
        'Оставить проект',
    'Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen.':
        'Проект открыт — диапазон из предпросмотра не взят.',
    'Projekt nicht gespeichert und keine Rettungskopie möglich: {why}':
        'Проект не сохранён, и резервная копия невозможна: {why}',
    'Projekt wiederherstellen':
        'Восстановить проект',
    'Projekt wird gespeichert …':
        'Сохранение проекта…',
    'Projekt wird gesucht …':
        'Поиск проекта…',
    'Prüfen':
        'Проверить',
    'Prüft Aufnahme …':
        'Проверка записи…',
    'Prüft Aufnahme … {p} %':
        'Проверка записи… {p} %',
    'Speichern und schliessen':
        'Сохранить и закрыть',
    'Trotzdem laden':
        'Всё равно загрузить',
    'Trotzdem schliessen':
        'Всё равно закрыть',
    'Ungespeicherte Änderungen von {when} gefunden.':
        'Найдены несохранённые изменения от {when}.',
    'Ungespeicherte Änderungen.':
        'Несохранённые изменения.',
    'Update wartet: Editor-Projekte werden gesichert …':
        'Обновление ждёт: проекты редактора сохраняются…',
    'Verwerfen und schliessen':
        'Отбросить и закрыть',
    'Wiederherstellen':
        'Восстановить',
    'Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die ganze Aufnahme ist, kann Fog Scout nicht bestätigen.':
        'У этой записи есть проект, который ни разу не был полностью проверен. Начало, конец и размер совпадают; является ли это всей записью, Fog Scout подтвердить не может.',
    'Zuordnung nicht geprüft':
        'Привязка не проверена',
    '{n} Projektdateien passen zu dieser Aufnahme – keine wurde geöffnet.':
        'Этой записи соответствуют файлы проекта ({n}) — ни один не открыт.',
    '● Änderungen':
        '● Изменения',
    '⚠ Mehrere Projektdateien – Auswahl nötig':
        '⚠ Несколько файлов проекта — выберите один',
    '⚠ Nicht gespeichert – {why}':
        '⚠ Не сохранено — {why}',
    '⚠ Nicht im Projekt gespeichert – lokal gesichert':
        '⚠ Не сохранено в проекте — сохранено локально',
    '⚠ Projekt ausserhalb geändert':
        '⚠ Проект изменён извне',
    '⚠ Projektdatei fehlt – Änderungen nur lokal gesichert':
        '⚠ Файл проекта отсутствует — изменения сохранены только локально',
    '⚠ Speichern hängt':
        '⚠ Сохранение зависло',
    '✓ Gespeichert {at}':
        '✓ Сохранено {at}',
    'Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S schreibt das Projekt; dazwischen hält der Editor einen lokalen Wiederherstellungsstand.':
        'Большой редактор сам сохраняет свой проект (через 1,5 с после изменения, никогда во время перетаскивания) — с резервными копиями и локальной копией на случай, если файл проекта не удастся записать. Выкл.: проект записывает только Ctrl+S; в промежутке редактор хранит локальное состояние для восстановления.',
    'Auf alle Clips':
        'Ко всем клипам',
    'Bild bei {at} der Aufnahme · {length} s ohne Ton':
        'Изображение в {at} записи · {length} с без звука',
    'Den Ausschnitt am Anfang des Clips in der Vorschau ziehen – dazwischen fährt die Kamera gleichmässig.':
        'Тяните рамку в начале клипа в предпросмотре — между началом и концом камера движется равномерно.',
    'Den Ausschnitt am Ende des Clips in der Vorschau ziehen.':
        'Тяните рамку в конце клипа в предпросмотре.',
    'Der Clip zeigt wieder das ganze Bild.':
        'Клип снова показывает всё изображение.',
    'Effekte entfernen':
        'Удалить эффекты',
    'Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start.':
        'Фиксированная рамка: начало и конец одинаковы — конечная рамка следует за начальной.',
    'End-Ausschnitt':
        'Конечная рамка',
    'Farbe auf alle {n} Clips übernommen.':
        'Цвет применён ко всем клипам ({n}).',
    'Heller oder dunkler – nur dieser Clip.':
        'Светлее или темнее — только этот клип.',
    'Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen.':
        'Яркость, контраст и насыщенность этого клипа — обратно как записано.',
    'Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton.':
        'Задерживает изображение в позиции воспроизведения на заданное время (клавиша P) — без звука.',
    'Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.':
        'Ярче или бледнее цвета, крайнее левое положение — чёрно-белое; только этот клип.',
    'Mehr oder weniger Kontrast – nur dieser Clip.':
        'Больше или меньше контраста — только этот клип.',
    'Ohne Bewegung':
        'Без движения',
    'Rückwärts':
        'Задом наперёд',
    'Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.':
        'Задом наперёд работает до {n} с на клип — сначала разрежьте этот клип.',
    'Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens {n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).':
        'Воспроизводит клип задом наперёд, вместе со звуком. Для этой записи не более {n} с на клип (иначе ffmpeg нужно слишком много памяти).',
    'Standbild am Abspielkopf einfügen':
        'Вставить кадр в позиции воспроизведения',
    'Standbild einfügen':
        'Вставить кадр',
    'Standbild eingefügt: {n} s ohne Ton.':
        'Кадр вставлен: {n} с без звука.',
    'Standbild hier einfügen':
        'Вставить кадр здесь',
    'Standbild – Clip {n} von {total}':
        'Кадр — клип {n} из {total}',
    'Start-Ausschnitt':
        'Начальная рамка',
    'Wie lange ein Standbild steht – für ein neues, oder für das markierte Standbild.':
        'Как долго держится кадр — для нового или для выбранного кадра.',
    'Zoom':
        'Зум',
    'Zoom entfernen':
        'Удалить зум',
    'Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – Esc beendet.':
        'Зум: тяните рамку в предпросмотре или её углы, чтобы увеличить/уменьшить — Esc завершает.',
    '{n}  Standbild {length} s':
        '{n}  Кадр {length} с',
    'Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig).':
        'Применяет яркость, контраст и насыщенность этого клипа ко всем клипам на шкале времени (один шаг, Ctrl+Z отменяет).',
    'Als Short anzeigen':
        'Показать как Short',
    'Beginnt hier':
        'Начало здесь',
    'Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.':
        'Текст показывается с позиции воспроизведения {n} с внизу Short.',
    'Der markierte Untertitel beginnt am Abspielkopf.':
        'Выбранный субтитр начинается на позиции воспроизведения.',
    'Der markierte Untertitel endet am Abspielkopf.':
        'Выбранный субтитр заканчивается на позиции воспроизведения.',
    'Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen.':
        'Предпросмотр показывает готовое вертикальное видео с заголовком и субтитрами — рисунки и цензура есть в экспорте, здесь не показываются.',
    'Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen.':
        'В этом монтаже слишком много частей, рисунков или субтитров для одного экспорта: разделите его на два экспорта.',
    'Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.':
        'Short длится не более {limit} мин, этот монтаж — {seconds} с: сократите его.',
    'Endet hier':
        'Конец здесь',
    'Entfernen':
        'Удалить',
    'Entfernt den markierten Untertitel.':
        'Удаляет выбранный субтитр.',
    'Erst den Text des Untertitels eingeben.':
        'Сначала введите текст субтитра.',
    'Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min':
        'Вертикальное 1080×1920 для YouTube Shorts и TikTok, не более 3 мин',
    'Schriftgrösse des Titels.':
        'Размер шрифта заголовка.',
    'Short / TikTok (9:16)':
        'Short / TikTok (9:16)',
    'Short 1080×1920, {fps} fps':
        'Short 1080×1920, {fps} fps',
    'Text eingeben, dann „Untertitel am Abspielkopf“':
        'Введите текст, затем «Субтитр в позиции»',
    'Titel':
        'Заголовок',
    'Titel oben (leer = keiner)':
        'Заголовок сверху (пусто = нет)',
    'Unscharfer Hintergrund':
        'Размытый фон',
    'Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der 9:16-Ausschnitt unter Bild) füllt das Hochformat.':
        'Размытый фон: вся картинка игры посередине, та же картинка размыта сверху и снизу. Обрезка: середина (или обрезка 9:16 в разделе «Изображение») заполняет вертикальный кадр.',
    'Untertitel':
        'Субтитры',
    'Untertitel am Abspielkopf':
        'Субтитр в позиции',
    'Zuschnitt 9:16':
        'Обрезка 9:16',
    'gross':
        'крупный',
    'klein':
        'мелкий',
    'mittel':
        'средний',
    '⚠ länger als {n} min – so nicht exportierbar':
        '⚠ длиннее {n} мин — так экспортировать нельзя',
    '(Datei fehlt – wird nicht exportiert)':
        '(файл отсутствует — не экспортирован)',
    'Beginnt am Abspielkopf':
        'Начинается на позиции воспроизведения',
    'Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt ihn am meisten. Aus: beide gleich laut wie eingestellt.':
        'Звук игры сам становится тише, пока играет музыка — «сильно» приглушает больше всего. Выкл.: оба звучат с заданной громкостью.',
    'Der markierte Ton-Clip beginnt am Abspielkopf.':
        'Выбранный аудиоклип начинается на позиции воспроизведения.',
    'Die Musik wird am Anfang des Clips lauter.':
        'Музыка плавно нарастает в начале клипа.',
    'Die Musik wird zum Ende des Clips leiser.':
        'Музыка плавно затухает к концу клипа.',
    'Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im Export läuft die Musik weiter.':
        'Предпросмотр проигрывает и музыку — кадры в предпросмотре беззвучны, в экспорте музыка продолжает играть.',
    'Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die Spur A2 legen – oder die Datei direkt auf A2 ziehen.':
        'Поместить свой аудио- или видеофайл (музыка, комментарий) на дорожку A2 в позиции воспроизведения — или перетащите файл на A2.',
    'Höchstens {n} Ton-Clips.':
        'Не более {n} аудиоклипов.',
    'Kein Ton in {file}.':
        'В {file} нет звука.',
    'Keine Ton- oder Videodatei: {file}':
        'Не аудио- и не видеофайл: {file}',
    'Lautstärke':
        'Громкость',
    'Lautstärke der ganzen Spur A2.':
        'Громкость всей дорожки A2.',
    'Lautstärke des Spieltons im fertigen Clip.':
        'Громкость звука игры в готовом клипе.',
    'Lautstärke nur dieses Ton-Clips.':
        'Громкость только этого аудиоклипа.',
    'Lese {file} …':
        'Чтение {file}…',
    'Musik aus':
        'Затухание музыки',
    'Musik ein':
        'Нарастание музыки',
    'Musik hinzufügen':
        'Добавить музыку',
    'Musik hinzufügen …':
        'Добавить музыку…',
    'Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“':
        'Перетащите сюда музыку или комментарий — или правый щелчок «Добавить музыку…»',
    'Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt.':
        'Убирает выбранный аудиоклип с дорожки A2 — файл остаётся.',
    'Noch keine Musik – Spielton wie aufgenommen.':
        'Музыки пока нет — звук игры как записан.',
    'Spielton':
        'Звук игры',
    'Spielton unter Musik':
        'Игра под музыкой',
    'Ton und Video':
        'Аудио и видео',
    'Ton-Clip entfernen':
        'Удалить аудиоклип',
    'Ton-Clip {file} entfernt – die Datei bleibt.':
        'Аудиоклип {file} удалён — файл остаётся.',
    'leicht':
        'слабо',
    'stark':
        'сильно',
    '{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.':
        '{file} на A2 с {at} — звук игры под ним становится тише.',
    '{file}: {start} – {end} der Datei, im Clip ab {at}':
        '{file}: {start} – {end} файла, в клипе с {at}',
    '{n} Ton-Clip(s) auf A2.':
        'Аудиоклипов на A2: {n}.',
    'Als Montage öffnen …':
        'Открыть как монтаж…',
    "Anderes Bildformat: Die Zensur-Kästen verdecken hier je zwei Stellen, die der ersten Aufnahme und die umgerechnete – bitte prüfen.":
        "Другой формат кадра: каждая рамка цензуры закрывает здесь два места – как в первой записи и пересчитанное. Проверьте, пожалуйста.",
    'Andere Grösse ({w}×{h}) – im Export mit schwarzen Rändern eingepasst.':
        'Другой размер ({w}×{h}) — при экспорте вписывается с чёрными полосами.',
    'Aufnahme fehlt oder ist nicht lesbar: {file}':
        'Запись отсутствует или не читается: {file}',
    'Eine Montage übernimmt keinen Bereich aus der Vorschau.':
        'Монтаж не берёт диапазон из предпросмотра.',
    'Erst wenn das Projekt geladen ist.':
        'Только после загрузки проекта.',
    'Für eine Montage mindestens zwei Videos markieren.':
        'Выберите хотя бы два видео для монтажа.',
    'Höchstens {n} Aufnahmen in einer Montage.':
        'Не более {n} записей в монтаже.',
    'Jetzt eine Montage – sie wird unter Clips → Montagen gespeichert. Das Projekt der Runde bleibt, wie es zuletzt gespeichert war.':
        'Теперь это монтаж — он сохраняется в Clips → Montagen. Проект раунда остаётся таким, каким был сохранён последний раз.',
    'Montage aus {n} Aufnahmen':
        'Монтаж из записей: {n}',
    'Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}':
        'Не удаётся открыть монтаж — нет его первой записи: {file}',
    'Montage {date}':
        'Монтаж {date}',
    'Nicht gefunden: {files} – ihre Clips sind rot, Exportieren geht erst, wenn sie entfernt sind.':
        'Не найдено: {files} — их клипы красные; экспорт заработает, когда они будут удалены.',
    'Nur lesen':
        'Только чтение',
    'Trotzdem verwenden':
        'Всё равно использовать',
    'Video nicht lesbar: {file}':
        'Видео не читается: {file}',
    '{file} ist nicht mehr dieselbe Aufnahme wie beim Speichern.':
        '{file} уже не та запись, что была при сохранении.',
    '{file}: {n} Clip(s) angehängt.':
        '{file}: добавлено клипов: {n}.',
    'Audiomediathek':
        'Аудиотека',
    'Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt Ton, sobald du zurück im Editor bist.':
        'Audio Library открыта в браузере — скачанные треки появятся в разделе «Звук», когда вы вернётесь в редактор.',
    'Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:':
        'Новое в папке загрузок — щелчок помещает на A2 в позиции воспроизведения:',
    'Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene MP3s erscheinen hier darunter.':
        'Открывает фонотеку YouTube (Audio Library) в браузере: бесплатная музыка и эффекты, разрешённые для видео (без претензий Content ID). Скачанные MP3 появятся ниже.',
    'Status, aktuelle Map und deine Runden auf einen Blick':
        'Состояние, текущая карта и ваши раунды с первого взгляда',
    'Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen':
        'Все карты с обозначениями — просмотр, показ вручную, свои изображения и заметки',
    'Was im Spiel erscheint, wo und wie gross':
        'Что показывается в игре, где и какого размера',
    'Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert':
        'Ваши раунды, убийства и время ожидания — хранятся только на этом ПК',
    'Runden, Clips und Screenshots – abspielen, schneiden, aufräumen':
        'Раунды, клипы и скриншоты — смотреть, резать, наводить порядок',
    'Alles, was Fog Scout tut – suchen mit Strg+F':
        'Всё, что делает Fog Scout — поиск через Ctrl+F',
    'Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche':
        'Что делала программа — для справки и поиска неполадок',
    'Übersicht öffnen':
        'Открыть обзор',
    'Funktionen':
        'Функции',
    'aktiv':
        'активно',
    'wartet auf DBD':
        'ожидание DBD',
    'nimmt auf':
        'запись',
    'verbunden':
        'подключено',
    'verbindet …':
        'подключение…',
    'Fehler – Details im Log':
        'Ошибка — подробности в журнале',
    'nur unter Windows':
        'Только Windows',
    'HWiNFO fehlt':
        'Нет HWiNFO',
    'Mediensteuerung nicht verfügbar':
        'Управление медиа недоступно',
    'Anmeldung nötig':
        'Нужен вход',
    'keine Client-ID':
        'нет Client ID',
    'Suche leeren':
        'Очистить поиск',
    'Runden · BP/h erst mit Match-Daten':
        'раунды · для BP/ч нужны данные матчей',
    'Verbindung prüfen …':
        'Проверить подключение…',
    '{n} Marken':
        'Метки: {n}',
    '1 Marke':
        '1 метка',
    'Keine Aufnahme passt zu den Filtern oben.':
        'Ни одна запись не подходит под фильтры выше.',
    'Kein Clip passt zu den Filtern oben.':
        'Ни один клип не подходит под фильтры выше.',
    'Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus.':
        'Строк нет — журнал пуст, или поиск и категории скрывают всё.',
    'OBS nicht verbunden':
        'OBS не подключён',
    'Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt sie.':
        'Убийства, побеги и очки крови здесь учитываются без своих игр — их показывает роль «Свои игры».',
    'Keine Runden in dieser Auswahl – „Filter zurücksetzen“ zeigt wieder alle.':
        'В этой выборке нет раундов — «Сбросить фильтры» снова покажет все.',
    'In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, Entkommen und Bloodpoints.':
        'Ни один раунд этой выборки не связан с матчем на странице статистики — поэтому нет убийств, побегов и очков крови.',
    'Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        'Убийства, побеги и очки крови берутся со страницы статистики — для этого один раз настройте данные матчей.',
    'Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende erkannt wurde). Zuletzt: {map}, {when}.':
        'Не засчитано: {n} × конец раунда не распознан (следующая карта появилась раньше, чем был распознан конец). Последний: {map}, {when}.',
    '{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und eingetragenen Farming-Gegnern erkannt.':
        '{n} × сыграно без Fog Scout, засчитано по данным матчей. «Сегодня» их не учитывает. Фарм здесь распознаётся по коротким сериям против тех же противников, полным очкам и указанным партнёрам по фарму.',
    '{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '{n} × конец раунда не распознан, но засчитан с длительностью со страницы статистики.',
    '{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – nicht gezählt. Zuletzt: {map}, {when}.':
        '{n} × карта прочитана неверно посреди матча (на странице статистики уже шёл матч) — не засчитано. Последний: {map}, {when}.',
    'Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller Spielsprachen und in Abkürzungen.':
        'Ни одна карта не подходит под «{text}». Поиск учитывает названия карт и миров на всех языках игры и сокращения.',
    'Leert das Suchfeld und zeigt wieder alle Maps.':
        'Очищает поле поиска и снова показывает все карты.',
    '{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n1. „API-Key holen“ und den Key hier einfügen.\n2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n3. Anhaken, wo {ki} helfen darf.':
        '{ki} помогает только по вашему нажатию и только предлагает — ничего не выполняется без подтверждения.\n1. «Получить ключ API» и вставьте ключ сюда.\n2. «Пополнить баланс» — подписка {ki} здесь не действует.\n3. Отметьте, где {ki} может помогать.',
    'Zeigt in der Musikkarte, was in Spotify als Nächstes kommt. Gelesen wird nur die Warteschlange.\n1. Im Developer-Dashboard „Create app“ anlegen (API „Web API“), als Redirect URI genau {uri}\n2. Die Client-ID hier einfügen.\n3. „Mit Spotify verbinden“.':
        'Показывает в карточке музыки, что будет дальше в Spotify. Читается только очередь.\n1. «Create app» в Developer Dashboard (API «Web API»), Redirect URI — точно {uri}\n2. Вставьте сюда Client ID.\n3. «Подключить Spotify».',
    'Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, höchstens 100 am Tag.\n1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\nFür Playlists einmal neu verbinden.':
        'Клипы Fog Scout загружает сам, раунды — только по запросу; никогда в лобби или во время раунда, не больше 100 в день.\n1. Создайте проект в Google Cloud Console и включите «YouTube Data API v3».\n2. Создайте OAuth-клиент «Приложение для ПК» и опубликуйте экран согласия.\n3. Загрузите сюда файл JSON, затем «Подключить YouTube».\nДля плейлистов подключитесь ещё раз.',
    'Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).':
        'Читает Client ID и client secret из файла «client_secret_….json», который Google предлагает скачать после создания OAuth-клиента («Download JSON»). Файл только читается и остаётся на месте; secret сохраняется в настройках с шифрованием Windows (иначе только до выхода из программы).',
    'Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.':
        'Открывает вход Google в браузере (только право «загрузка видео»). Затем браузер возвращается на 127.0.0.1, и программа хранит согласие на этом ПК с шифрованием Windows (иначе только до выхода из программы). Для этого она один раз слушает свободный порт, только во время входа.',
    'Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.':
        'Открывает вход Spotify в браузере. После вашего согласия браузер возвращается на 127.0.0.1, и программа хранит согласие (с шифрованием Windows, только на этом ПК — иначе только до выхода из программы). Для этого она один раз слушает этот порт, только во время входа.',
    '({how})':
        '({how})',
    '{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird er nicht gespeichert.':
        '{ki}: ключ API действует только до выхода из программы — шифрование Windows недоступно, поэтому он не сохраняется.',
    '{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu eintragen oder „Key löschen“.':
        '{ki}: сохранённый ключ не удаётся прочитать на этом ПК — введите его снова или нажмите «Удалить ключ».',
    'OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'Пароль OBS действует только до выхода из программы — шифрование Windows недоступно, поэтому он не сохраняется.',
    'OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist nicht verfügbar.':
        'Пароль OBS хранится незашифрованным — шифрование Windows недоступно.',
    'Spotify: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'Spotify: подключено — только до выхода из программы, шифрование Windows недоступно.',
    'Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): {names}.':
        'Хранится незашифрованным (с прежних времён, шифрование Windows недоступно): {names}.',
    'YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'YouTube: client secret действует только до выхода из программы — шифрование Windows недоступно, поэтому он не сохраняется.',
    'YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'YouTube: подключено — только до выхода из программы, шифрование Windows недоступно.',
    'nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar':
        'только для этого сеанса — шифрование Windows недоступно',
    'unverschlüsselt gespeichert (alt)':
        'хранится незашифрованным (старое)',
    'verschlüsselt gespeichert':
        'хранится в зашифрованном виде',
    'Befehlspalette':
        'Палитра команд',
    'Suchen':
        'Поиск',
    'Vorschläge':
        'Предложения',
    'OBS-Verbindung':
        'Подключение к OBS',
    'Port und Passwort von OBS stehen unter Verbindungen → OBS.':
        'Порт и пароль OBS — в «Подключения → OBS».',
    'Qualität: {word} – {mbps} Mbit/s bei {size}':
        'Качество: {word} — {mbps} Мбит/с при {size}',
    'Qualität: Einstellungen prüfen':
        'Качество: проверьте настройки',
    'Qualität: gemessen wird während einer Aufnahme':
        'Качество: измеряется во время записи',
    '{words} (letzte Aufnahme)':
        '{words} (последняя запись)',
    'gut':
        'хорошее',
    'knapp':
        'на грани',
    'matschig':
        'мыльное',
    'Einstellungen prüfen':
        'проверьте настройки',
    'Qualität verbessern …':
        'Улучшить качество…',
    'OBS-Werte zurücksetzen':
        'Вернуть значения OBS',
    'Aufnahmequalität':
        'Качество записи',
    'In OBS einstellen':
        'Задать в OBS',
    'Empfohlen (in OBS einzustellen):':
        'Рекомендуется (задать в OBS):',
    'Diese Werte lassen sich nur in OBS selbst einstellen – Fog Scout zeigt, wo.':
        'Эти значения можно задать только в самом OBS — Fog Scout показывает где.',
    'Einstellen geht erst nach der Aufnahme.':
        'Настройки можно изменить только после записи.',
    'Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):':
        'Fog Scout задаёт в OBS (старые значения сохраняются):',
    'Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?':
        'Вернуть значения OBS, которые были до «Задать в OBS»?',
    'Nichts einzustellen.':
        'Нечего задавать.',
    'OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen.':
        'OBS записывает — измените качество после записи.',
    'In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten.':
        'Задано в OBS — перезапустите OBS один раз, чтобы все значения точно применились.',
    'OBS-Einstellungen zurückgesetzt.':
        'Настройки OBS восстановлены.',
    'OBS nimmt mit der Qualität „wie Stream“ bzw. „klein“ auf – „Kaum unterscheidbare Qualität“ ist viel schärfer.':
        'OBS записывает с качеством «как у трансляции» или «маленький» — «Неотличимое качество» намного чётче.',
    'OBS skaliert das Bild herunter ({base} → {out}) – das macht es weich.':
        'OBS уменьшает изображение ({base} → {out}) — от этого оно мягкое.',
    'OBS nimmt mit {fps} Bildern pro Sekunde auf – 60 wirken in Bewegung viel klarer.':
        'OBS записывает {fps} кадров в секунду — 60 выглядят намного чётче в движении.',
    'Der CPU-Encoder kommt nicht mit (übersprungene Bilder) – den Encoder der Grafikkarte nehmen.':
        'Кодировщик CPU не успевает (пропущенные кадры) — используйте кодировщик видеокарты.',
    'Die Bitrate ist für dieses Bild zu niedrig – die Ratensteuerung des Encoders auf CQP 18 stellen (siehe Anleitung).':
        'Битрейт слишком низкий для этого изображения — установите управление битрейтом кодировщика на CQP 18 (см. шаги).',
    'Die Bitrate reicht knapp – mit CQP 18 bleibt das Bild auch in schnellen Szenen scharf.':
        'Битрейта едва хватает — с CQP 18 изображение остаётся чётким и в быстрых сценах.',
    'Ausgabeauflösung = Basisauflösung ({size})':
        'Выходное разрешение = базовое разрешение ({size})',
    'Bildrate 60':
        'Частота кадров 60',
    'Aufnahmequalität „Kaum unterscheidbare Qualität“':
        'Качество записи «Неотличимое качество»',
    'Aufnahme nicht mehr herunterskalieren':
        'Отключить масштабирование записи',
    'OBS → Einstellungen → Ausgabe (Modus „Einfach“) → Aufnahme:':
        'OBS → Настройки → Вывод (режим «Простой») → Запись:',
    'Aufnahmequalität: „Kaum unterscheidbare Qualität, große Dateigröße“':
        'Качество записи: «Неотличимое качество, большой размер файла»',
    'Encoder: Hardware (NVENC/AMD/QSV), wenn vorhanden':
        'Кодировщик: аппаратный (NVENC/AMD/QSV), если доступен',
    'Aufnahmeformat: MKV oder Hybrid-MP4':
        'Формат записи: MKV или гибридный MP4',
    'Video: Ausgabeauflösung = Basisauflösung, Bildrate 60':
        'Видео: выходное разрешение = базовое разрешение, частота кадров 60',
    'OBS → Einstellungen → Ausgabe (Modus „Erweitert“) → Reiter „Aufnahme“:':
        'OBS → Настройки → Вывод (режим «Расширенный») → вкладка «Запись»:',
    'Video-Encoder: NVIDIA NVENC H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Видеокодировщик: NVIDIA NVENC H.264 или HEVC (не «Использовать кодировщик потока»)',
    'Ausgabe neu skalieren: aus':
        'Масштабировать вывод: выкл.',
    'x264: Frequenzsteuerung CRF, Wert 18, Voreinstellung veryfast':
        'x264: управление битрейтом CRF, значение 18, предустановка veryfast',
    'Frequenzsteuerung: CQP, CQ-Level 18 (HEVC 20)':
        'Управление битрейтом: CQP, уровень CQ 18 (HEVC 20)',
    'Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf: zwei Durchläufe (Viertelauflösung)':
        'Предустановка: P5: Slow (хорошее качество), настройка: высокое качество, многопроходный режим: два прохода (четверть разрешения)',
    'Profil: high (HEVC: main), Keyframe-Intervall: 2 s':
        'Профиль: high (HEVC: main), интервал ключевых кадров: 2 с',
    'Danach eine kurze Runde aufnehmen – die Karte zeigt die neue Bitrate.':
        'Затем запишите короткий раунд — карточка покажет новый битрейт.',
    'Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt „In OBS einstellen“ ein, die alten Werte werden gemerkt.':
        'Что делает запись размытой и как лучше настроить OBS — то, что можно задать запросом (выходное разрешение, частота кадров, качество записи в простом режиме), задаёт «Задать в OBS», старые значения сохраняются.',
    'Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.':
        'Возвращает значения OBS, которые были до «Задать в OBS».',
    'Clips und Editor':
        'Клипы и редактор',
    'Sicherung und Ordner':
        'Резервные копии и папки',
    'Wann aufgenommen wird':
        'Когда записывать',
    'Video-Encoder: AMD HW H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Видеокодировщик: AMD HW H.264 или HEVC (не «Использовать кодировщик потока»)',
    'Frequenzsteuerung: CQP, QP-Werte 18 (HEVC 20)':
        'Управление битрейтом: CQP, значения QP 18 (HEVC 20)',
    'Voreinstellung: Qualität':
        'Предустановка: качество',
    'Video-Encoder: QuickSync H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Видеокодировщик: QuickSync H.264 или HEVC (не «Использовать кодировщик потока»)',
    'Frequenzsteuerung: ICQ (oder CQP), Wert 18':
        'Управление битрейтом: ICQ (или CQP), значение 18',
    'Target Usage: TU1 bis TU4 – kleiner = bessere Qualität':
        'Target usage: от TU1 до TU4 — меньше = лучше качество',
    'Video-Encoder: der Grafikkarten-Encoder (NVENC, AMF oder QuickSync), wenn OBS einen anbietet – sonst x264':
        'Видеокодировщик: кодировщик видеокарты (NVENC, AMF или QuickSync), если OBS его предлагает — иначе x264',
    'Video-Encoder: einen eigenen wählen (nicht „Stream-Encoder verwenden“), am besten den der Grafikkarte, wenn OBS einen anbietet':
        'Видеокодировщик: выберите отдельный (не «Использовать кодировщик потока»), лучше всего видеокарты, если OBS его предлагает',
    'Frequenzsteuerung: gleichbleibende Qualität (CQP, CQ, ICQ oder CRF) um 18 statt einer festen niedrigen Bitrate':
        'Управление битрейтом: постоянное качество (CQP, CQ, ICQ или CRF) около 18 вместо низкого фиксированного битрейта',
    'Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.':
        'Оценка по битрейту, разрешению, частоте кадров и кодеку — содержимое изображения, движение, предустановка кодировщика и источник влияют на результат.',
    'Start und Meldungen':
        'Запуск и уведомления',
    'Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.':
        'Fog Scout может запускаться вместе с Windows и тихо ждать в области уведомлений (рядом с часами), пока не запустится DBD. Уведомление о лобби звуком сообщает, что матч найден.',
    'Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.':
        'Открывает в проводнике папку с настройками, раундами, журналом и резервными копиями.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Bilder im Bild-Editor an {ki} schicken“ einschalten und einen API-Key eintragen.':
        'Выкл. — включите «Отправлять изображения из редактора изображений в {ki}» в «Настройки → Подключения → {ki}» и введите ключ API.',
    'Ausschnitt ausserhalb des Bildes':
        'обрезка за пределами изображения',
    'Bereich unkenntlich machen ({x} %, {y} %)':
        'Скрыть область ({x} %, {y} %)',
    'Bilder im Bild-Editor an {ki} schicken':
        'Отправлять изображения из редактора изображений в {ki}',
    'Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'На изображениях могут быть имена игроков — в {ki} они попадают только когда вы нажимаете «Предложить», в уменьшенном виде и только в памяти; уже зацензуренные области остаются зацензуренными. Вопросы по статистике отправляют только количества и доли по роли, убийце, карте, региону и времени суток — ни одного отдельного раунда, никаких имён игроков.',
    '{ki} hat keine Antwort gegeben.':
        '{ki} не ответил.',
    '{ki} zur Statistik fragen: „{q}“':
        'Спросить {ki} о статистике: «{q}»',
    '{ki}: Key eingetragen, {ki} ist überall aus.':
        '{ki}: ключ введён, {ki} везде выключен.',
    'Das Bild hat sich inzwischen geändert – bitte neu vorschlagen.':
        'Изображение тем временем изменилось — запросите предложение заново.',
    'Das Bild kann Spielernamen zeigen – es geht nur auf Klick an {ki} ({ki_host}), verkleinert und nur im Speicher.':
        'На изображении могут быть имена игроков — оно попадает в {ki} ({ki_host}) только по щелчку, в уменьшенном виде и только в памяти.',
    'Das Bild lässt sich nicht für {ki} verkleinern.':
        'Не удаётся уменьшить изображение для {ki}.',
    'Das Standbild liess sich nicht lesen – nichts gesendet.':
        'Не удалось прочитать кадр — ничего не отправлено.',
    'Die Statistik liess sich nicht zusammenfassen – Details im Log.':
        'Не удалось обобщить статистику — подробности в журнале.',
    'Drehung ohne Winkel':
        'поворот без угла',
    'Farbe ohne Werte':
        'цвет без значений',
    'Farbe: Helligkeit {b} %, Kontrast {c} %, Sättigung {s} %':
        'Цвет: яркость {b} %, контраст {c} %, насыщенность {s} %',
    'In der Suche Statistik-Fragen an {ki} stellen':
        'Задавать {ki} вопросы по статистике в поиске',
    'Kasten ausserhalb des Bildes':
        'область за пределами изображения',
    'Kippen':
        'Отразить по вертикали',
    'Noch keine Runden – {ki} hätte nichts zum Auswerten.':
        'Раундов пока нет — {ki} не на что смотреть.',
    'Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.':
        'Слишком мало раундов — {ki} получает статистику только начиная с {n} раундов.',
    'Der Update-Ordner ist ein Link – Download abgelehnt.':
        'Папка обновлений является ссылкой — загрузка отклонена.',
    'YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: ошибка входа ({error}) — проверьте Client ID и Client Secret и нажмите «Подключить YouTube» ещё раз.',
    'Schickt deine Bitte und das Bild, wie es hier zu sehen ist (bereits zensierte Bereiche bleiben zensiert), an {ki}; nichts wird geändert, bevor du übernimmst.':
        'Отправляет {ki} ваше пожелание и изображение в показанном здесь виде (уже зацензуренные области остаются зацензуренными); ничего не меняется, пока вы не примените.',
    'Schickt die Frage und Zähler/Quoten deiner Runden an {ki} – keine einzelne Runde, keine Namen':
        'Отправляет {ki} вопрос и количества/доли ваших раундов — ни одного отдельного раунда, никаких имён',
    'Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        'Отправляет также изображение в позиции воспроизведения (в уменьшенном виде, уже зацензуренные области остаются зацензуренными) — так {ki} может, например, зацензурить имена. На изображении могут быть имена игроков.',
    'Spiegeln':
        'Отразить',
    'Spiegeln ohne Richtung':
        'отражение без направления',
    'Standbild mitsenden':
        'Отправить кадр',
    'Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken':
        'Отправлять кадры из записей в редакторе клипов в {ki}',
    'Um {deg}° drehen':
        'Повернуть на {deg}°',
    'Vergisst den Vorschlag; das Bild bleibt, wie es ist.':
        'Забывает предложение; изображение остаётся как есть.',
    'Zensur nur mit Standbild':
        'цензура только с кадром',
    'Zensur: {style}':
        'Цензура: {style}',
    'Zuschneiden auf {w} × {h} %':
        'Обрезать до {w} × {h} %',
    'unbekannte Art der Zensur':
        'неизвестный вид цензуры',
    'unbekannter Schritt':
        'неизвестный шаг',
    'z. B. Spielernamen verpixeln, auf 16:9 zuschneiden, etwas heller':
        'например, пикселизировать имена игроков, обрезать до 16:9, чуть ярче',
    'zu viele Kästen':
        'слишком много областей',
    'Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf „Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.':
        'Показывает вкладку «{ki}» в редакторе изображений: вы пишете, что сделать с изображением (пикселизировать имена, обрезать, ярче), и по «Предложить» ваше пожелание и уменьшенное изображение отправляются {ki}. На изображении могут быть имена игроков; уже зацензуренные области остаются зацензуренными.',
    'Erlaubt im grossen Clip-Editor das Häkchen „Standbild mitsenden“: dann geht das Bild an der Abspielposition mit, und {ki} kann z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        'Разрешает флажок «Отправить кадр» в большом редакторе клипов: тогда отправляется и изображение в позиции воспроизведения, и {ki} может, например, зацензурить имена. На изображении могут быть имена игроков.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner Runden je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'Показывает строку «Спросить {ki} о статистике» в поиске (Ctrl+F). Отправляются ваш вопрос и количества/доли ваших раундов по роли, убийце, карте, региону и времени суток — ни одного отдельного раунда, никаких имён игроков.',
    'Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).':
        'Запуск: окно готово через {total} с после старта программы (из них {before} с до Python).',
    'Haiku – am günstigsten':
        'Haiku — самая дешёвая',
    'Zuletzt benutzt: {model}.':
        'Последняя использованная: {model}.',
    'Opus – am genauesten':
        'Opus — самая точная',
    'Sonnet – halber Preis':
        'Sonnet — вдвое дешевле',
    'Modell':
        'Модель',
    'Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat {month}. Abgerechnet wird in der {ki_site}.':
        'Стоимость (оценка по прейскуранту): в этом сеансе {session} за запросы ({n}), в этом месяце {month}. Счета — в {ki_site}.',
    '{ki}: Welcher Build läuft am besten?':
        '{ki}: какая сборка работает лучше всего?',
    '{ki}: Woche zusammenfassen':
        '{ki}: итоги недели',
    'Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?':
        'Подведи итоги моей недели по сравнению с прошлой: что стало лучше, что хуже?',
    'Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?':
        'Какие из моих навыков работают лучше всего — отдельно за убийцу и за выжившего?',
    'Fog Scout ist abgestürzt':
        'Fog Scout аварийно завершился',
    'Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.':
        'Fog Scout неожиданно завершился {when}. «Копировать диагностику» помещает в буфер обмена отчёт с местами сбоя — чтобы сообщить о нём на GitHub или в чате. Отчёт не содержит ключей, названий или адресов серверов.',
    '{ki} hat keine Stelle gefunden, die heraussticht.':
        '{ki} не нашёл выделяющегося момента.',
    '{ki} sieht sich {n} Standbilder an …':
        '{ki} смотрит кадры ({n})…',
    'Highlights finden':
        'Найти лучшие моменты',
    'Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu drei Stellen für einen Short. Die Bilder können Spielernamen zeigen.':
        'Отправляет {ki} маленькие кадры монтажа (равномерно и в метках F8, уже зацензуренные области остаются зацензуренными); {ki} называет до трёх моментов для Short. На изображениях могут быть имена игроков.',
    'Schlägt vor, nur diesen Teil zu behalten – erst „Übernehmen“ ändert den Schnitt.':
        'Предлагает оставить только эту часть — монтаж меняет только «Применить».',
    'Namen beim Zuschauen':
        'Имена при наблюдении',
    'Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben.':
        'Ставит области на имена так, как DBD показывает их при наблюдении: список слева, выше, и имя вверху по центру — при необходимости сдвиньте их.',
    'Setzt einen Kasten dorthin, wo DBD im Match die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        'Ставит область туда, где DBD показывает имена выживших в матче (внизу слева на картинке игры) — при необходимости сдвиньте её.',
    'Aufnahme zeigen':
        'Показать запись',
    'Aufnahme abspielen':
        'Воспроизвести запись',
    'Zu dieser Runde gibt es keine Aufnahme.':
        'У этого раунда нет записи.',
    'Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet.':
        'Запись этого раунда скрыта фильтрами страницы «Записи».',
    'Sitzungen':
        'Сессии',
    'Killer/Survivor':
        'Убийца/Выживший',
    '{n} K':
        '{n} У',
    '{n} S':
        '{n} В',
    'Ø Dauer einer Sitzung':
        'Ср. длительность сессии',
    'Ø Runden je Sitzung':
        'Ср. раундов за сессию',
    'Ø Warten':
        'Ср. ожидание',
    'Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung unter „Letzte Runden“.':
        'Сессия заканчивается после {n} мин без раунда. Действуют фильтры выше — с фильтром роли сессия учитывает только раунды этой роли. Ср. убийства, побеги и BP — со страницы статистики. Двойной щелчок показывает раунды сессии в «Последних раундах».',
    'Blutpunkte-Stand – letzter Wert {per}':
        'Баланс очков крови — последнее значение {per}',
    'Cap erreicht':
        'Лимит достигнут',
    'Cap in ≈ {n} Runden':
        'Лимит примерно через {n} раундов',
    'Cap: {cap}':
        'Лимит: {cap}',
    'Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.':
        'Баланс очков крови ещё не прочитан — он берётся из лобби после раунда.',
    '{when}: Stand {bp} BP':
        '{when}: баланс {bp} BP',
    '+{n} Level':
        '+{n} ур.',
    '+{n} P':
        '+{n} P',
    'Eine Zeile oben anklicken, um den Verlauf zu sehen.':
        'Щёлкните строку выше, чтобы увидеть тренд.',
    'Keine Matches mit Prestige in dieser Auswahl.':
        'В этой выборке нет матчей с престижем.',
    'Level':
        'Уровень',
    'Matches':
        'Матчи',
    'Noch kein Prestige in dieser Auswahl – es kommt aus den Match-Daten (Userscript ab Version 3).':
        'В этой выборке пока нет престижа — он берётся из данных матчей (юзерскрипт версии 3 или новее).',
    'Prestige':
        'Престиж',
    'Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: Level pro Woche in den letzten {days} Tagen – daraus folgt die Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur Charaktere aus deinen Match-Daten.':
        'Нажмите строку, чтобы увидеть динамику персонажа. Темп: уровней в неделю за последние {days} дн. — по нему оценивается время до следующего престижа. Учитываются только персонажи из данных ваших матчей.',
    'Prestige von {name} {per}':
        'Престиж {name} {per}',
    'Zuletzt':
        'Последняя игра',
    'Zuwachs':
        'Прирост',
    '{when}: Prestige {p} · Level {level}':
        '{when}: престиж {p} · уровень {level}',
    '+{n} weitere':
        '+ ещё {n}',
    'Charaktere':
        'Персонажи',
    'Höchster':
        'Максимум',
    'Level diese Woche':
        'Уровней за неделю',
    'Main':
        'Основной',
    'Meilenstein: {name} ist jetzt Prestige {p}':
        'Достижение: у {name} теперь престиж {p}',
    'Nächstes P':
        'След. P',
    'P100 erreicht':
        'P100 достигнут',
    'Prestige gesamt':
        'Престиж всего',
    'alle Charaktere':
        'все персонажи',
    'seit Montag':
        'с понедельника',
    '{k} Killer · {s} Survivor':
        'убийца {k} · выживший {s}',
    '{name} ist jetzt Prestige {p}':
        'У {name} теперь престиж {p}',
    '{name} · Level {level}':
        '{name} · уровень {level}',
    '{n} Level/Woche':
        '{n} ур./нед.',
    '≈ 1 Tag':
        '≈ 1 день',
    '≈ 1 Woche':
        '≈ 1 неделя',
    '≈ {n} Tage':
        '≈ {n} дн.',
    '≈ {n} Wochen':
        '≈ {n} нед.',
    '{n} Charaktere':
        'Персонажи: {n}',
    'P100':
        'P100',
    '{n}× Killer':
        '{n}× убийца',
    '{n}× Survivor':
        '{n}× выживший',
    '{n}× Farming':
        '{n}× фарм',
    '{n}× Custom Game':
        '{n}× своя игра',
    '{n}× ohne Rolle':
        '{n}× без роли',
    'Zeigt, was diese Kachel zählt':
        'Показывает, что считает эта плитка',
    'Diese Runden sind durch die Filter der Statistik ausgeblendet.':
        'Эти раунды скрыты фильтрами статистики.',
    'Automatisch (zuletzt benutztes Gerät)':
        'Автоматически (последнее использованное устройство)',
    'Dunkle Fläche hinter den Eingaben':
        'Тёмный фон за вводом',
    'EINGABEN':
        'ВВОД',
    'Eingaben im Spiel':
        'Ввод в игре',
    'Gamepad':
        'Геймпад',
    'Gerät':
        'Устройство',
    'Tastatur und Maus':
        'Клавиатура и мышь',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.':
        'Полупрозрачный тёмный фон со скруглёнными углами за клавишами.',
    'wartet auf eine Runde':
        'ожидание раунда',
    'Eingaben mit der Aufnahme speichern (für den Clip-Editor)':
        'Сохранять ввод вместе с записью (для редактора клипов)',
    'Gelesen werden nur W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad – nur während einer Runde und nur, solange DBD vorne ist. Gesendet wird nichts; gespeichert nur mit dem Häkchen oben, als Datei neben der eigenen Aufnahme.':
        'Считываются только W, A, S, D, Q, E, R, пробел, Shift, Ctrl, кнопки мыши и геймпад — только во время раунда и только пока DBD на переднем плане. Ничего не отправляется; сохраняется только с флажком выше, как файл рядом с вашей записью.',
    'Aus der Datei neben der Aufnahme (Overlay › Eingaben › „Eingaben mit der Aufnahme speichern“). Clips aus F8 haben keine.':
        'Из файла рядом с записью («Оверлей › Ввод › Сохранять ввод вместе с записью»). У клипов F8 его нет.',
    'Die Karte mit den gedrückten Tasten der Runde kommt ins fertige Video – an der gewählten Ecke, im Takt des Schnitts (Tempo und Rückwärts eingerechnet).':
        'Карточка с зажатыми клавишами раунда попадает в готовое видео — в выбранном углу, синхронно с монтажом (с учётом темпа и обратного воспроизведения).',
    'Dunkle Fläche hinter den Tasten':
        'Тёмный фон за клавишами',
    'Ecke':
        'Угол',
    'Eine halb durchsichtige dunkle Fläche hinter der Karte.':
        'Полупрозрачный тёмный фон за карточкой.',
    'Eingaben im Export zeigen':
        'Показывать ввод в экспорте',
    'Höhe der Karte im Verhältnis zur Bildhöhe.':
        'Высота карточки относительно высоты изображения.',
    'Welche Ansicht die Karte zeigt – automatisch das Gerät, das gerade benutzt wurde.':
        'Какой вид показывает карточка — автоматически устройство, которое только что использовалось.',
    'Wo die Karte im Bild liegt.':
        'Где карточка находится на изображении.',
    '{ki} baut einen Short aus {n} Standbildern …':
        '{ki} собирает Short из кадров ({n})…',
    'Clip um Moment':
        'Клип вокруг момента',
    'Der Schnitt hat sich inzwischen geändert – bitte noch einmal.':
        'Монтаж тем временем изменился — попробуйте снова.',
    'Der Schnitt wird der markierte Moment ({before} s davor bis {after} s danach).':
        'Монтаж становится выбранным моментом (от {before} с до до {after} с после).',
    'Die Bilder liessen sich nicht lesen.':
        'Не удалось прочитать изображения.',
    'F8-Marke':
        'Метка F8',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden.':
        'Сейчас невозможно — сначала завершите текущую правку.',
    'Kein Ladebildschirm am Anfang oder Ende gefunden.':
        'В начале и в конце экран загрузки не найден.',
    'Kein Leerlauf gefunden.':
        'Участков простоя не найдено.',
    'Ladebildschirm abschneiden':
        'Вырезать экран загрузки',
    'Leerlauf kürzen':
        'Убрать простой',
    'Momente':
        'Моменты',
    'Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst „Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen.':
        'Отправляет {ki} кадры в найденных моментах (по клавишам, звуку игры и меткам F8, только в виде чисел) и монтаж; {ki} предлагает целый Short — диапазон, замедление, заголовок, субтитры. Монтаж меняет только «Применить». На изображениях могут быть имена игроков.',
    'Schneidet Stellen heraus, an denen mindestens {n} s nichts gedrückt war (aus den Eingaben der Aufnahme) – ein Schritt zum Rückgängigmachen.':
        'Вырезает участки, где ничего не было зажато хотя бы {n} с (по вводу записи) — один шаг отмены.',
    'Sehe mir Anfang und Ende an …':
        'Просмотр начала и конца…',
    'Short vorschlagen':
        'Предложить Short',
    'Sieht sich die ersten und letzten {n} s an und schneidet einen schwarzen Anfang oder ein schwarzes Ende weg – ein Schritt zum Rückgängigmachen.':
        'Просматривает первые и последние {n} с и вырезает чёрное начало или конец — один шаг отмены.',
    'laut':
        'громко',
    'viele Tasten':
        'много клавиш',
    '{n} Leerlauf-Stelle(n) gekürzt ({seconds} s) – Strg+Z macht es rückgängig.':
        'Убрано участков простоя: {n} ({seconds} с) — Ctrl+Z отменяет.',
    '{n} schwarze Stelle(n) abgeschnitten ({seconds} s) – Strg+Z macht es rückgängig.':
        'Вырезано чёрных участков: {n} ({seconds} с) — Ctrl+Z отменяет.',
    'Anordnen':
        'Расставить',
    'Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · Tab = nächstes Element · Esc = fertig':
        'Расстановка — и в игре: тяните элементы · стрелки = точно (Shift = 10 px) · Tab = следующий элемент · Esc = готово',
    'Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. Strg+Mausrad ändert die Grösse, Esc beendet.':
        'Расстановка: тяните любой элемент мышью — в предпросмотре и прямо в игре. Ctrl+колесо меняет размер, Esc завершает.',
    'Automatisch: im schwarzen Rand neben dem Spielbild bzw. neben dem DBD-Fenster. Frei platzieren: „Anordnen“ oder eine Schnellposition.':
        'Автоматически: в чёрной полосе рядом с картинкой игры или рядом с окном DBD. Чтобы разместить свободно: «Расставить» или быстрое место.',
    'CPU, GPU, RAM':
        'CPU, GPU, RAM',
    'Callout-Karte der Map':
        'Карта с обозначениями',
    'Die Linien in der Vorschau mit „Anordnen“ ziehen – Karte, Systemwerte, Heute und Musik bleiben im Balken dazwischen.':
        'Тяните линии в предпросмотре с «Расставить» — карта, системные данные, «Сегодня» и музыка остаются между ними в полосе.',
    'Elemente':
        'Элементы',
    'Entsperren: wieder verschiebbar':
        'Открепить: снова можно перемещать',
    'Fokus':
        'Фокус',
    'Frei platzieren: „Anordnen“, eine Schnellposition oder Vorgabe „eigene Position“.':
        'Чтобы разместить свободно: «Расставить», быстрое место или настройка «своя позиция».',
    'Gesperrt – erst entsperren':
        'Закреплён — сначала открепите',
    'Gilt für alle Elemente':
        'Действует для всех элементов',
    'Grenzen und Platz':
        'Границы и место',
    'Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen':
        'Линия границы: тяните её туда, докуда могут доходить элементы в полосе',
    'Grösse und Deckkraft':
        'Размер и непрозрачность',
    'Grösse von {name}: Ecke ziehen':
        'Размер {name}: тяните за угол',
    'Klick auf ein Element wählt es. Mit „Anordnen“: Element ziehen = verschieben (der gestrichelte Rahmen zeigt, wo es landet), an der Ecke ziehen oder Strg+Mausrad = Grösse, Rechtsklick = Menü. Ende mit „Fertig“ oder Esc.':
        'Щелчок по элементу выбирает его. С «Расставить»: тянуть элемент = переместить (пунктирная рамка показывает, куда он встанет), тянуть угол или Ctrl+колесо = размер, правый щелчок = меню. Завершить — «Готово» или Esc.',
    'Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel':
        'Щелчок выбирает элемент · «Расставить» включает перемещение — здесь и в игре',
    'Klick wählt {name}':
        'Щелчок выбирает {name}',
    'Layout für {size}':
        'Раскладка для {size}',
    'Läuft gerade':
        'Сейчас играет',
    'Mitte':
        'по центру',
    'Nach {where} legen (mit Rand)':
        'Поставить: {where} (с отступом)',
    'Runden und Zeit heute':
        'Раунды и время сегодня',
    'Schnellposition':
        'Быстрое место',
    'Sperren':
        'Закрепить',
    'Sperren: im Modus „Anordnen“ nicht mehr verschiebbar':
        'Закрепить: больше не перемещается в «Расставить»',
    'Stil, Abstand, Grenzen':
        'Стиль, отступ, границы',
    'Tasten und Gamepad':
        'Клавиши и геймпад',
    'Timer, Bilanz, Server':
        'Таймер, итоги, сервер',
    'Verhalten':
        'Поведение',
    'Zeilen':
        'Строки',
    'Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)':
        'Вернуть на автоматическое место (в чёрной полосе, рядом с остальными)',
    'eigener Platz':
        'своё место',
    'eingerastet':
        'привязано',
    'graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        'серые линии в полосах = границы (выкл.) — перетаскивание одной включает их',
    'links Mitte':
        'слева по центру',
    'oben Mitte':
        'вверху по центру',
    'rastet an Mitte, Balken und anderen ein (Alt = frei)':
        'привязывается к центру, полосам и другим элементам (Alt = свободно)',
    'rechts Mitte':
        'справа по центру',
    'unten Mitte':
        'внизу по центру',
    '{name} entsperrt.':
        '{name}: откреплено.',
    '{name} gesperrt – bleibt beim Anordnen, wo es ist.':
        '{name}: закреплено — остаётся на месте при расстановке.',
    '{name} ist gesperrt – das Schloss in der Liste löst es':
        '{name}: закреплено — замок в списке открепляет',
    '{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü':
        '{name}: тянуть = переместить · угол или Ctrl+колесо = размер · правый щелчок = меню',
    'Üblicher Platz':
        'Обычное место',
    '„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.':
        '«Тест оверлея» сразу показывает карту, с «Расставить» вы перетаскиваете её туда.',
    'Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. Esc oder nochmal klicken beendet es.':
        'Только предпросмотр: список и настройки убраны, навигация узкая — вся площадь для расстановки. Esc или ещё один щелчок завершает.',
    'Englisch':
        'Английский',
    'Deutsch':
        'Немецкий',
    'Französisch':
        'Французский',
    'Spanisch':
        'Испанский',
    'Spanisch (Mexiko)':
        'Испанский (Мексика)',
    'Italienisch':
        'Итальянский',
    'Polnisch':
        'Польский',
    'Portugiesisch (Brasilien)':
        'Португальский (Бразилия)',
    'Türkisch':
        'Турецкий',
    'Spielsprache selbst erkennen und anhaken':
        'Определять язык игры и отмечать его автоматически',
    'Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.':
        'Язык игры «{lang}» определён (баннер «{text}») — отмечен автоматически.',
    'Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. Nur am Rundenstart, nie mitten im Match.':
        'Если DBD запущена на языке, который здесь не отмечен, и баннер карты однозначно совпадает с картой на этом языке, Fog Scout отметит его сам — карта появится уже в том же раунде. Только в начале раунда, никогда посреди матча.',
    'Russisch':
        'Русский',
    'Chinesisch (vereinfacht)':
        'Китайский (упрощённый)',
    'Chinesisch (traditionell)':
        'Китайский (традиционный)',
    'Japanisch':
        'Японский',
    'Koreanisch':
        'Корейский',
    'Zuordnen zu':
        'Назначить',
    'Gruppieren nach':
        'Группировать по',
    'Killer-Perk {n}':
        'Перк убийцы {n}',
    'Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst du unter „Standbild“ ein oder ziehst seinen Rand.':
        'У стоп-кадра нет начала и конца для обрезки — задайте его длину в «Кадр» или потяните за край.',
    '100 % entkommen · leer = weniger als {n} Runden':
        '100 % сбежал · пусто = меньше {n} раундов',
    '{row} · {column}: {value} ({n} Runden)':
        '{row} · {column}: {value} ({n} раундов)',
    'Verbindung und Ergebnis':
        'Соединение и результат',
    'Verbindung':
        'Соединение',
    'Killer-Runden':
        'Раунды за убийцу',
    'Survivor-Runden':
        'Раунды за выжившего',
    'BP ohne':
        'BP без',
    'Perk-Paar':
        'Пара перков',
    'Form':
        'Форма',
    'Runde der Sitzung':
        'Раунд сессии',
    'Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): Lässt du nach ein paar Runden nach?':
        'Результат по странице статистики по дням недели и времени суток (блоки по {h} ч) — ячейке нужно не меньше {n} раундов. Ниже то же по месту раунда в сессии (сессия заканчивается после {m} минут без раунда): сдаёте ли вы после нескольких раундов?',
    'Überleben':
        'Выживание',
    'Ø überlebt':
        'Ø прожито',
    'Gegnerischer Killer':
        'Убийца-противник',
    'Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur Survivor-Matches, die beide Werte kennen.':
        'Какую часть матча вы прожили за выжившего: ваше время в матче, делённое на общую длительность по странице статистики (с версии 3 юзерскрипта). Только матчи за выжившего, где известны оба значения.',
    'Ping unter {n} ms':
        'Пинг ниже {n} мс',
    'Ping {lo}–{hi} ms':
        'Пинг {lo}–{hi} мс',
    'Ping über {n} ms':
        'Пинг выше {n} мс',
    'mit Aussetzern':
        'со сбоями',
    'ohne Aussetzer':
        'без сбоев',
    'Killer – Ø Kills nach Wochentag und Uhrzeit':
        'Убийца — Ø убийств по дням недели и времени суток',
    'Survivor – Anteil entkommen nach Wochentag und Uhrzeit':
        'Выживший — доля побегов по дням недели и времени суток',
    'Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von dort (Einstellungen → Match-Daten).':
        'В этой выборке пока нет раундов с результатом со страницы статистики — убийства и побеги берутся оттуда (Настройки → Данные матчей).',
    '{n}. Runde':
        '{n}-й раунд',
    'ab der {n}. Runde':
        'С {n}-го раунда',
    "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "В этой выборке пока нет матчей за выжившего с общей длительностью — страница статистики даёт её с версии 3 юзерскрипта (Настройки → Данные матчей → Официальные данные матчей → «Установить скрипт»).",
    '{share} des Matches':
        '{share} матча',
    '{n} Survivor-Matches':
        'Матчей за выжившего: {n}',
    'Killer – Median Wartezeit {per}':
        'Убийца — медиана ожидания {per}',
    'Survivor – Median Wartezeit {per}':
        'Выживший — медиана ожидания {per}',
    '{when}: Median {time} · {n} Runden':
        '{when}: медиана {time} · {n} раундов',
    'Keine Wartezeiten dieser Rolle in dieser Auswahl.':
        'В этой выборке нет времени ожидания для этой роли.',
    'Zeile FPS (HWiNFO)':
        'Строка FPS (HWiNFO)',
    'Punkte-Ansicht': 'Вид очков',
    'Ringe mit Symbolen': 'Кольца со значками',
    'Balken': 'Полосы',
    'Eine Zeile': 'Одна строка',
    'Gezählte Punkte je Kategorie (Score Events)': 'Подсчитанные очки по категориям (события счёта)',
    'Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts (BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).':
        'Показывает под таймером очки этого раунда по категориям, подсчитанные по событиям счёта справа вверху (BRU/DEV/HUN/SAC или OBJ/SUR/ALT/BOL, в тысячах; MAX = категория заполнена).',
    'Zuletzt auf dieser Map (Datum, Ergebnis)':
        'Последний раз на этой карте (дата, результат)',
    'Serie der laufenden Sitzung (ab 3K / Entkommen)':
        'Серия текущей сессии (от 3K / побег)',
    'Zuletzt hier: {date} · {result}':
        'Последний раз здесь: {date} · {result}',
    'Zuletzt hier: {date}':
        'Последний раз здесь: {date}',
    '{n} × ENTKOMMEN':
        '{n} × ПОБЕГ',
    'SERIE ':
        'СЕРИЯ ',
    'Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.':
        'Строка в системных значениях вкл/выкл: кадры в секунду, только если их измеряет HWiNFO (читается из общей памяти HWiNFO, никогда из игры). По умолчанию выключено.',
    'Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.':
        'Показывает под итогом, когда вы в последний раз играли на этой карте – с результатом, если раунд связан с данными страницы статистики (убийства или побег), иначе только дату.',
    'Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der laufenden Sitzung – Farming zählt nicht.':
        'Строка «Серия» в «Сегодня»: сколько побед (убийца, от 3 убийств) или побегов (выживший) подряд в текущей сессии; фарм не считается.',
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'GitHub-Limit erreicht – erneut ab {time}':
        'Лимит GitHub исчерпан – повторите после {time}',
    'Platz für ca. {n} Runden':
        'Места примерно на {n} раундов',
    'Platz für ca. 1 Runde':
        'Места примерно на 1 раунд',
    'Aufnahmen nachtragen …':
        'Добавить недостающие записи …',
    'Aufnahmen nachtragen':
        'Добавить недостающие записи',
    'Marken-Clips abbrechen':
        'Остановить клипы по меткам',
    'Marken als einzelne Clips speichern':
        'Сохранить метки как отдельные клипы',
    'Während einer Aufnahme wird nichts nachgetragen.':
        'Во время записи ничего не добавляется.',
    'Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner.':
        'Во время записи ничего не добавляется – OBS сейчас пишет в папку записей.',
    'Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, geschrieben in den letzten {days} Tagen).':
        'Видео без записи в списке не найдено (поиск: папка записей и «Farming», за последние {days} дн.).',
    '{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf (weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite Aufnahmen.':
        '{n} видео ({size}) в папке записей не относятся ни к одной записи:\n{list}\n\nДобавить их в список как записи без карты? Файлы не переименовываются, и Fog Scout никогда не удаляет их сам (ни при нехватке места, ни по истечении дней фарма) — удалить их можете только вы, на странице «Записи».',
    'Nachtragen':
        'Добавить',
    'Marken-Clips: {done} von {total} …':
        'Клипы по меткам: {done} из {total} …',
    'Marken-Clips werden abgebrochen …':
        'Остановка клипов по меткам …',
    'Marken-Clips werden vorbereitet …':
        'Подготовка клипов по меткам …',
    'Marken-Clips fehlgeschlagen: {error}':
        'Клипы по меткам не созданы: {error}',
    'Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.':
        'Клипы по меткам: сохранено {made}, уже были {there}, не удалось {failed}.',
    'Aufnahmen nachgetragen: {n}':
        'Записей добавлено: {n}',
    'Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste.':
        'Ничего не добавлено – файлов больше нет или они уже в списке.',
    'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.':
        'Ищет в папке записей (и в «Farming») видео за последние 30 дней, которые не относятся ни к одной записи – например, собственные имена OBS или остатки после сбоя – и после подтверждения добавляет их как записи без карты. Ничего не переименовывается и не удаляется.',
    'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.':
        'Останавливает «Сохранить метки как отдельные клипы» после текущего клипа; готовые клипы остаются.',
    'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.':
        'Вырезает по клипу на каждую метку F8 раунда (длиной как мгновенный клип, до метки, без перекодирования) в папку «Clips». Метки, клип которых уже есть, пропускаются.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm.':
        'С начала матча баннер карты не распознан – «Сканировать экран» ({keys}) ищет название карты на экране.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf dem Bildschirm.':
        'С начала матча баннер карты не распознан – «Сканировать» в окне управления ищет название карты на экране.',
    'Map nicht erkannt':
        'Карта не распознана',
    'Wartezeit gegen EST.':
        'Ожидание против EST.',
    'Median Abweichung':
        'Медиана отклонения',
    'Innerhalb ±1 min':
        'В пределах ±1 мин',
    'Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: + = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat.':
        'Реальное ожидание минус оценка «EST.», которую DBD показывает в начале поиска: + = ждали дольше оценки. Только раунды, поиск которых программа видела.',
    'Ladezeit':
        'Время загрузки',
    'Ø Ladezeit':
        'Ø загрузка',
    'Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit.':
        'От найденного лобби до конца экрана загрузки (вместе с ожиданием в лобби) – только если программа видела и то и другое. У пользовательских игр нет времени загрузки.',
    'Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.':
        'В этой выборке пока нет раундов с ожиданием и EST.',
    'Noch keine Ladezeiten in dieser Auswahl.':
        'В этой выборке пока нет времени загрузки.',
    'Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde':
        'Сообщать, если после начала матча баннер карты не распознан',
    'Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.':
        'Если через минуту после экрана загрузки баннер карты не появился, Fog Scout один раз за раунд подскажет, как помочь кнопкой «Сканировать экран» — со звуком и уведомлением, даже когда DBD на переднем плане; никогда в своих играх.',
    # 1.57: the other survivors' loadouts
    'Als Survivor zeigt Dead by Daylight im Pausenmenü (Esc), was die anderen Survivor mitnehmen. Fog Scout liest das nur aus dem Bild, solange das Menü offen ist (ein paar Blicke je Runde), und zeigt die Perks danach als Raute neben jedem Mitspieler – Item und Add-ons auf Wunsch daneben. Als Killer zeigt das Menü nur die Opfergaben der Survivor – die stehen dann neben ihnen. Nichts wird gespeichert oder gesendet; Spielernamen liest es nur, um gleich aussehende Survivor auseinanderzuhalten, und nur im Arbeitsspeicher. Einmal kurz Esc drücken reicht.':
        'Играя за выжившего, меню паузы Dead by Daylight (Esc) показывает, что взяли другие выжившие. Fog Scout считывает это только с изображения, пока меню открыто (несколько взглядов за раунд), и затем показывает навыки ромбом рядом с каждым союзником – предмет и улучшения рядом по желанию. За убийцу меню показывает только подношения выживших – они появляются рядом с ними. Ничего не сохраняется и не отправляется; имена игроков читаются только чтобы различить одинаково выглядящих выживших, и только в памяти. Достаточно один раз нажать Esc.',
    'Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.':
        'Нажмите Esc один раз во время матча – Fog Scout считает снаряжение других выживших (за убийцу – их подношения) с изображения меню и затем покажет его рядом с ними. Ничего не сохраняется и не отправляется.',
    'Opfergabe neben den Perks':
        'Подношение рядом с навыками',
    'Item und Add-ons neben den Perks':
        'Предмет и улучшения рядом с навыками',
    'LOADOUTS':
        'СНАРЯЖЕНИЕ',
    'Loadouts':
        'Снаряжение',
    'Loadouts der Mitspieler':
        'Снаряжение союзников',
    'Loadouts der Mitspieler aus dem Menü gelesen ({n} Perks).':
        'Снаряжение союзников считано из меню ({n} навыков).',
    'Opfergaben der Survivor aus dem Menü gelesen ({n}).':
        'Подношения выживших считаны из меню ({n}).',
    'Neben der Survivor-Liste':
        'Рядом со списком выживших',
    'Perks der Mitspieler':
        'Навыки союзников',
    # 1.57.3: the loadouts' look
    'In einer Reihe':
        'В один ряд',
    'Bild aus dem Menü (wie im Spiel)':
        'Картинка из меню (как в игре)',
    'Erkannte Perks (eigene Icons)':
        'Распознанные перки (свои значки)',
    'Raute (2×2)':
        'Ромб (2×2)',
    'Unter dem Namen':
        'Под именем',
    'Neben der Liste stehen die Perks als Raute, unter dem Namen in einer Reihe; die Darstellung ist an einer eigenen Position wählbar.':
        'Рядом со списком перки показаны ромбом, под именем — в ряд; вид можно выбрать при собственной позиции.',
    # 1.57.4: offerings
    'Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.':
        'Подношение — маленький шестиугольник рядом с навыками, скрытое — «?». За убийцу показываются только подношения выживших — без этой галочки ничего.',
    'Das Item und seine zwei Add-ons als kleine Felder neben den Perks.':
        'Предмет и два его улучшения — маленькие квадраты рядом с навыками.',
    # 1.57.49: on / off switches of the overlay elements
    'Ein oder aus':
        'Вкл. или выкл.',
    'Ein – zum Ausschalten klicken':
        'Вкл. – нажмите, чтобы выключить',
    'Aus – zum Einschalten klicken':
        'Выкл. – нажмите, чтобы включить',
    'Infos im Overlay eingeblendet.':
        'Информация показана в оверлее.',
    'Infos im Overlay ausgeblendet.':
        'Информация скрыта в оверлее.',
    'Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Перезапуск сейчас невозможен: идёт раунд, OBS ведёт запись или сохраняется клип. Попробуйте позже.',
    "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen.":
        "Запись чёрная – только оверлей, без изображения игры ({n}-й раунд подряд): {file}. OBS больше не показывает DBD: перезапустите DBD или OBS и выберите в DBD в разделе «Графика» режим «Оконный полноэкранный».",
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten.':
        'На записи только неподвижная картинка ({n}-й раунд подряд): {file}. OBS не записывает запущенную игру – зависшее или другое окно (например, лаунчер): перезапустите DBD или OBS.',
    'Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert (ohne Zugangsdaten). Das Programm startet danach neu.':
        'Вернуть все настройки к исходному состоянию? Раунды, данные матчей, свои изображения и заметки сохранятся; текущие настройки сначала сохраняются в backup (без учётных данных). После этого программа перезапустится.',
    'settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.':
        'settings.json: неподходящие значения заменены значениями по умолчанию: {names}.',
    'Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als settings.json.broken erhalten. Danach Fog Scout neu starten.':
        'Сбросить настройки к значениям по умолчанию? Старый файл сохранится как settings.json.broken. Затем снова запустите Fog Scout.',
    'Die Einstellungen konnten nicht zurückgesetzt werden.':
        'Не удалось сбросить настройки.',
    'Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).':
        'Не удалось сохранить настройки – ничего не сброшено ({error}).',
    'Einstellungen vor dem Zurücksetzen gesichert: {name}':
        'Настройки сохранены перед сбросом: {name}',
    'Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'С OBS Fog Scout сам записывает каждый раунд и называет его по карте и роли. F8 сохраняет клип, редактор его обрезает.',
    # 1.57.73: the overlay element "Diagramme" (charts.py, app_charts.py)
    'Altruismus':
        'Альтруизм',
    'BLOODPOINTS':
        'ОЧКИ КРОВИ',
    'Bilanz auf dieser Map':
        'Итоги на этой карте',
    'Bloodpoints bis zur Obergrenze':
        'Очки крови до предела',
    'Brutalität':
        'Жестокость',
    'CPU':
        'ЦП',
    'CPU-Last':
        'Загрузка ЦП',
    'DIAGRAMME':
        'ГРАФИКИ',
    'DIESE MAP':
        'ЭТА КАРТА',
    'Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor tot oder entkommen.':
        'Ваши раунды на карте этого раунда в той же роли: за убийцу – сколько раз 0–4 убийства, за выжившего – погиб или сбежал.',
    'Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.':
        'Последний считанный в лобби запас очков крови – полосой до предела в 5 миллионов.',
    'Diagramme':
        'Графики',
    'Die Auslastung des Prozessors in den letzten zehn Minuten.':
        'Загрузка процессора за последние десять минут.',
    'Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).':
        'FPS за последние десять минут – только при запущенном HWiNFO (как у системных значений).',
    'Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.':
        'Убийства в каждом раунде за убийцу сегодня, последний – светлым; из данных матчей страницы статистики.',
    'Die Temperatur der Grafikkarte in den letzten zehn Minuten.':
        'Температура видеокарты за последние десять минут.',
    'Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte (Einstellungen → Erkennung).':
        'Очки, подсчитанные справа вверху, по категориям вашей роли, полные при 10 000 – нужен подсчёт очков (Настройки → Распознавание).',
    'Dunkle Fläche hinter den Diagrammen':
        'Тёмная область за графиками',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.':
        'Полупрозрачная тёмная область со скруглёнными углами за графиками.',
    'LETZTE 10':
        'ПОСЛЕДНИЕ 10',
    'FPS':
        'FPS',
    'FPS-Verlauf (HWiNFO)':
        'FPS по времени (HWiNFO)',
    'Letzte 10 Runden (gut, mittel, schlecht)':
        'Последние 10 раундов (хорошо, средне, плохо)',
    'GPU':
        'ГП',
    'Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, leerer Ring: noch ohne Match-Daten.':
        'Зелёный: за убийцу 3 убийства и больше, за выжившего – сбежал; серый: 2 убийства; красный: меньше или погиб; пустой круг: данных матча ещё нет.',
    'Hinterlist':
        'Коварство',
    'Höchstens {n} Diagramme auf einmal – mehr passt nicht in den Balken.':
        'Не больше {n} графиков сразу – больше не поместится в полосу.',
    'Jäger':
        'Охотник',
    'KILLS HEUTE':
        'УБИЙСТВА СЕГОДНЯ',
    'Kills heute je Runde (Killer)':
        'Убийства сегодня по раундам (убийца)',
    'Kühnheit':
        'Смелость',
    'Opferung':
        'Жертвоприношение',
    'PUNKTE':
        'ОЧКИ',
    'Ping, Punkte, Kills …':
        'Пинг, очки, убийства …',
    'Punkte dieser Runde je Kategorie':
        'Очки этого раунда по категориям',
    'RUNDENZEIT':
        'ВРЕМЯ РАУНДА',
    'Rundenzeit gegen den Schnitt der Map':
        'Время раунда против среднего на карте',
    'SUCHE HEUTE':
        'ПОИСК СЕГОДНЯ',
    'Schnitt':
        'Среднее',
    'Suchzeit heute je Runde':
        'Время поиска сегодня по раундам',
    'Welche Diagramme':
        'Какие графики',
    'Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.':
        'Сколько уже идёт раунд, рядом со средней длительностью ваших раундов на этой карте.',
    'Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.':
        'Сколько длился поиск в лобби перед каждым раундом сегодня.',
    'Ziel':
        'Цель',
    'entk.':
        'сбеж.',
    'jetzt':
        'сейчас',
    '{w} von {n}':
        '{w} из {n}',
    'Ø {n}':
        'ср. {n}',
    'Ø {t}':
        'ср. {t}',
    # 1.57.74: looks and density of the charts
    'Dichte':
        'Плотность',
    'Kartentisch':
        'Картографический стол',
    'Glas':
        'Стекло',
    'Kompakt (eine Zeile je Diagramm)':
        'Компактно (одна строка на график)',
    'Normal (Diagramm unter dem Titel)':
        'Обычно (график под заголовком)',
    'Aussehen':
        'Вид',
    # 1.57.75: views of the system values (sysview)
    'Zeilen (wie bisher)':
        'Строки (как раньше)',
    'Kurven (FPS, GPU, CPU)':
        'Кривые (FPS, ГП, ЦП)',
    'Messleisten':
        'Шкалы',
    'Zwei Zeilen (kompakt)':
        'Две строки (компактно)',
    'gedrosselt':
        'троттлинг',
    # 1.57.76: the overview follows the game, columns "Betrieb"
    'Aufnahmen öffnen':
        'Открыть записи',
    'Custom Game – Lobby':
        'Своя игра – лобби',
    'Dead by Daylight läuft nicht':
        'Dead by Daylight не запущена',
    'Fenster':
        'Окно',
    'Map erkannt':
        'Карта распознана',
    'Platz':
        'Место',
    'Runde beendet':
        'Раунд окончен',
    'Spielsprachen':
        'Языки игры',
    'Suche läuft':
        'Идёт поиск',
    'Wartet auf das Map-Banner':
        'Ожидание баннера карты',
    'heiss':
        'горячо',
    'im grünen Bereich':
        'всё в норме',
    'keine Werte ohne Spiel':
        'нет значений без игры',
    'warm':
        'тепло',
    'Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.':
        'Открывает страницу «Записи» с вашими раундами, клипами и снимками.',
    'Details':
        'Подробнее',
    'Verlauf – Runden pro Stunde':
        'Динамика – раунды в час',
    'Verlauf – Runden pro Tag':
        'Динамика – раунды в день',
    'Verlauf – Runden pro Woche':
        'Динамика – раунды в неделю',
    'Wann du spielst – Runden nach Wochentag und Uhrzeit':
        'Когда вы играете – раунды по дням недели и времени',
    '{row} · {column}: {n} Runden':
        '{row} · {column}: {n} раундов',
    '{when}: {n} Runden':
        '{when}: {n} раундов',
    'Öffnet die ausführliche Ansicht dazu.':
        'Открывает подробный вид.',
    'Dunkel (Hens)':
        'Тёмный (Hens)',
    'Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen „Dunkel“.':
        'Тёмные карты с hens333.com (Lethia и diesermerlin) в том виде, как они там – действует и в игре. Свои изображения и карты без тёмной версии берут «Тёмный».',
    'Öffnet das Log.':
        'Открывает журнал.',
    'Navigation ausklappen':
        'Развернуть навигацию',
    'Navigation einklappen (nur Symbole)':
        'Свернуть навигацию (только значки)',
    'Zurück zu {page}':
        'Назад: {page}',
    'Öffnet die Seite {page}.':
        'Открывает страницу «{page}».',
    'Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.':
        'Открывает калькулятор: время ремонта, лечения и другое по навыкам, предметам и улучшениям.',
    'Schliesst die gewählte Map (Esc).':
        'Закрывает выбранную карту (Esc).',
    'Kacheln':
        'Плитки',
    'Liste':
        'Список',
    'Hell':
        'Светлое',
    'Über':
        'О программе',
    'Über Fog Scout':
        'О Fog Scout',
    'Farbthema „Kartentisch“':
        'Тема «Картографический стол»',
    'Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.':
        'Отдельный вид: тёмно-зелёные поверхности, текст цвета бумаги, янтарный акцент. Цветной квадрат выше возвращает обычный вид с этим цветом.',
    'Stand der Verbindungen':
        'Состояние подключений',
    'Einrichten':
        'Настроить',
    'Map A–Z':
        'Карта А–Я',
    'Grösste zuerst':
        'Сначала самые большие',
    'Sortierung':
        'Сортировка',
    'Häufigste Maps – letzte {n} Tage':
        'Самые частые карты – последние {n} дн.',
    'Kills der letzten Killer-Runden':
        'Убийства в последних раундах за убийцу',
    'Rollen – letzte {n} Tage':
        'Роли – последние {n} дн.',
    'Wann du spielst – letzte {n} Tage':
        'Когда вы играете – последние {n} дн.',
    'ohne Rolle':
        'без роли',
    '{when} · {who} · {map}: {n} Kills':
        '{when} · {who} · {map}: убийств: {n}',
    'Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle.':
        'Открывает клип в большом редакторе – тот же отрезок, та же позиция.',
    'Add-on {n}':
        'Улучшение {n}',
    'Beispiel laden':
        'Загрузить пример',
    'Einsetzen':
        'Вставить',
    'Für alle übernehmen':
        'Применить ко всем',
    'Perk {n}':
        'Навык {n}',
    'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.':
        'Ставит этот навык в первое свободное место сборки, для которой он предложен.',
    'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.':
        'Заполняет калькулятор типичным случаем (четверо выживших на генераторах против убийцы) – чтобы попробовать. Текущий выбор теряется.',
    'Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt).':
        'Поворачивает эту карту на 90° по часовой стрелке (запоминается для карты).',
    'Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten.':
        'Выбрать своё изображение для этой карты – поставляемое сохраняется.',
    'Öffnet die Statistik.':
        'Открывает статистику.',
    'Alle zeigen':
        'Показать все',
    'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.':
        'Сбрасывает все фильтры этой строки – снова видны все записи или клипы. Сортировка и вид остаются.',
    'Die Kachel davor abspielen.':
        'Воспроизвести предыдущую плитку.',
    'Die nächste Kachel abspielen.':
        'Воспроизвести следующую плитку.',
    'Schliesst den Spieler.':
        'Закрывает проигрыватель.',
    'Kein Vorschaubild':
        'Нет изображения',
    'Bild wird erstellt …':
        'Создаётся изображение …',
    'Vorschaubild folgt nach der Runde':
        'Изображение появится после раунда',
    'Einrichtung fortsetzen':
        'Продолжить настройку',
    'Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast.':
        'Назад к мастеру настройки, к шагу, на котором вы его оставили.',
    'Zum vorherigen / nächsten Schnitt':
        'К предыдущему / следующему стыку',
    'Klicken klappt diesen Abschnitt ein oder aus.':
        'Щелчок сворачивает или разворачивает этот раздел.',
    'Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 oder -2 (relativ). Esc bricht ab.':
        'Щёлкните и введите время, Enter переходит туда – напр. 1:23.5, 83, +5 или -2 (относительно). Esc отменяет.',
    '„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.':
        '«{text}» – не время, напр. 1:23.5, 83 или +5.',
    # 1.57.111
    "Timer":
        "Таймеры",
    "TIMER":
        "ТАЙМЕР",
    "Timer {n}":
        "Таймер {n}",
    "Countdowns per Hotkey":
        "Обратный отсчёт по горячей клавише",
    "Dunkle Fläche hinter den Timern":
        "Тёмная подложка за таймерами",
    "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.":
        "Полупрозрачная тёмная подложка со скруглёнными углами за таймерами.",
    "Eigener Timer":
        "Свой таймер",
    "Sekunden":
        "Секунды",
    "Timer 1 starten":
        "Запустить таймер 1",
    "Timer 2 starten":
        "Запустить таймер 2",
    "Timer 3 starten":
        "Запустить таймер 3",
    "Timer 4 starten":
        "Запустить таймер 4",
    "Timer zurücksetzen":
        "Сбросить таймеры",
    "Ton, wenn ein Timer abgelaufen ist":
        "Звук, когда таймер истёк",
    "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.":
        "Воспроизводит звук уведомления Windows, как только таймер дойдёт до 0:00, – только на этом ПК, в игру ничего не передаётся.",
    "UNHOOK":
        "СНЯТИЕ",
    "Unhook-Schutz (alle Survivor)":
        "Защита после снятия с крюка (все выжившие)",
    "Chase starten/stoppen":
        "Запустить/остановить погоню",
    "Chase zurücksetzen":
        "Сбросить погоню",
    "Chase: andere Seite":
        "Погоня: другая сторона",
    "GEGNER":
        "СОПЕРНИК",
    "ICH":
        "Я",
    "{n} Chases · längste {time}":
        "Погонь: {n} · самая долгая {time}",
    "Ø Chase":
        "Ø погоня",
    "Beste Serie mit einem Killer":
        "Лучшая серия одним убийцей",
    "Letzte Runde ({map}) als Niederlage gezählt.":
        "Последний раунд ({map}) засчитан как поражение.",
    "Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.":
        "Записано для последнего раунда ({map}). Но фарм-раунды и свои игры не входят ни в одну серию.",
    "Letzte Runde ({map}) als Sieg gezählt.":
        "Последний раунд ({map}) засчитан как победа.",
    "Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende.":
        "Ещё нет сохранённого раунда – победа/поражение засчитывается только после конца раунда.",
    "Runde gewonnen":
        "Раунд выигран",
    "Runde verloren":
        "Раунд проигран",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "Серия этим убийцей или выжившим (победа от 3K)",
    "Sieg-Serie (Killer)":
        "Серия побед (убийца)",
    "Sieg-Serie {n}":
        "Серия побед {n}",
    "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.":
        "Показывает под таймером текущую серию и рекорд с убийцей этого раунда или выжившим – по данным страницы статистики, а пока их нет – по вашим горячим клавишам «Раунд выигран/проигран».",
    "{n} × SIEG":
        "{n} × ПОБЕДА",
    "{who}: Serie {n} · Rekord {best}":
        "{who}: серия {n} · рекорд {best}",
    "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen.":
        "Названия точно как в OBS. Переключение только между этими двумя сценами – если OBS сейчас показывает другую (например, сцену паузы), она остаётся. Работает и без включённой записи.",
    "OBS-Szene mit dem Spiel wechseln":
        "Менять сцену OBS вместе с игрой",
    "OBS-Szene nicht gewechselt: {error}":
        "Сцена OBS не переключена: {error}",
    "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen den beiden Szenen, die du hier nennst.":
        "Переключает OBS на вашу сцену матча в начале матча и обратно на сцену лобби после него – только между двумя сценами, которые вы здесь указали.",
    "Szene Lobby/Menü":
        "Сцена лобби/меню",
    "Szene im Match":
        "Сцена в матче",
    "Gewürfelt – {text}":
        "Выпало – {text}",
    "Killer würfeln":
        "Случайный убийца",
    "Killer-Perks":
        "Навыки убийцы",
    "Killer-Perks würfeln":
        "Случайные навыки убийцы",
    "Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.":
        "Круг убийц: осталось {n} из {total} – каждый выпадает один раз, затем круг начинается заново.",
    "Noch nichts gewürfelt.":
        "Пока ничего не выпало.",
    "Survivor-Perks":
        "Навыки выжившего",
    "Survivor-Perks würfeln":
        "Случайные навыки выжившего",
    "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im Spiel wird nichts gewählt.":
        "Выбирает случайного убийцу – никто не выпадет дважды, пока не выпали все. Только показывается здесь, в игре ничего не выбирается.",
    "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.":
        "Выбирает четыре случайных навыка убийцы из всех навыков игры.",
    "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.":
        "Выбирает четыре случайных навыка выжившего из всех навыков игры.",
    "Würfeln":
        "Случайный выбор",
    "HAKEN":
        "КРЮКИ",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "Стадии крюка выживших в карточке (за убийцу)",
    "Unhook-Timer beim Abhängen automatisch starten":
        "Автоматически запускать таймеры снятия при снятии с крюка",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "Автоматически останавливать часы погони при падении",
    "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse.":
        "Для этого Fog Scout во время раунда читает список выживших DBD слева на экране: только пиксели экрана этого списка (значки и штрихи, без имён), ничего из самой игры. Изменение засчитывается после двух одинаковых взглядов, то есть примерно через секунду. Работает при обычном размере HUD.",
    "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen in DBDs Survivor-Liste.":
        "За убийцу показывает строку со стадией крюка каждого выжившего (0, 1, 2; x = мёртв), прочитанной по штрихам в списке выживших DBD.",
    "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs Survivor-Liste, etwa eine Sekunde später.":
        "Запускает каждый слот таймера с «Защитой после снятия», как только выжившего сняли с крюка – по списку выживших DBD, примерно через секунду.",
    "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der Hotkey „Chase starten/stoppen“.":
        "Останавливает идущие часы погони 1v1, как только выживший в списке выживших DBD лежит на земле – как горячая клавиша «Запустить/остановить погоню».",
    "1v1":
        "1v1",
    "Chase-Uhr mit Spielstand":
        "Часы погони со счётом",
    "Oben in der Mitte":
        "Сверху по центру",
    "SCORE":
        "СЧЁТ",
    "Namen":
        "Имена",
    "1v1-Anzeigetafel im Spiel zeigen":
        "Показывать табло 1v1 в игре",
    "Anzeigetafel":
        "Табло",
    "Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein.":
        "Выключено – переключатель выше (или «1v1» в списке оверлея) включает часы погони.",
    "Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel":
        "Часы погони для 1v1 – время, счёт и табло в игре",
    "Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.":
        "Пусто = «Я» и «СОПЕРНИК». Не более 12 символов в имени.",
    "Namen, Spielstand, Hotkeys und das automatische Stoppen stehen auf der Seite „1v1“ links in der Navigation.":
        "Имена, счёт, горячие клавиши и автоматическая остановка – на странице «1v1» слева в навигации.",
    "Platz und Grösse im Overlay …":
        "Место и размер в оверлее …",
    "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.":
        "Показывает табло 1v1 вверху игрового экрана и включает часы погони с их горячими клавишами.",
    "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.":
        "Открывает страницу «Оверлей» с элементом «1v1» – там место, размер и непрозрачность.",
    "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.":
        "Запускает погоню отмеченной стороны или останавливает её – как горячая клавиша.",
    "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.":
        "Передаёт часы другой стороне; идущая погоня сначала останавливается.",
    "Setzt beide Zeiten und den Spielstand auf null.":
        "Обнуляет оба времени и счёт.",
    "Timer im Spiel":
        "Таймеры в игре",
    "1v1-Anzeigetafel":
        "Табло 1v1",
    "Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten":
        "Обратные отсчёты для защиты после снятия и навыков – запуск, сброс, клавиши",
    "Countdowns":
        "Обратные отсчёты",
    "Timer-Karte im Spiel zeigen":
        "Показывать карточку таймеров в игре",
    "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein.":
        "Выключено – переключатель выше (или «Таймеры» в списке оверлея) включает таймеры.",
    "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.":
        "Показывает карточку таймеров в игре и включает горячие клавиши таймеров.",
    "Startet diesen Timer (neu) – wie sein Hotkey.":
        "Запускает этот таймер (заново) – как его горячая клавиша.",
    "Setzt alle Timer zurück – wie der Hotkey.":
        "Сбрасывает все таймеры – как горячая клавиша.",
    "Automatik":
        "Автоматика",
    "Erkennung und Aufnahme":
        "Распознавание и запись",
    "Im Spiel sichtbar":
        "Видно в игре",
    "Was jeder Timer zählt, die Tasten, der Ton und das automatische Starten stehen auf der Seite „Timer“ links in der Navigation.":
        "Что считает каждый таймер, клавиши, звук и автоматический запуск – на странице «Таймеры» слева в навигации.",
    "Platz und Aussehen im Overlay …":
        "Место и вид в оверлее …",
    "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.":
        "Открывает страницу «Оверлей» с элементом «Таймеры» – там место, размер, непрозрачность и вид карточки.",
    "WIN":
        "ПОБЕДА",
    "LOSE":
        "ПРОИГР.",
    "W":
        "В",
    "L":
        "П",
    "Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30":
        "раундов ещё не сверено – страница показывает только последние 30",
    "Abgleichen …":
        "Сверить …",
    "Abgleichen":
        "Сверка",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "Напоминать, если много раундов ещё не сверено со страницей статистики",
    "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden dazugekommen sind. Nur mit eingerichteten Match-Daten.":
        "Страница статистики показывает только последние 30 матчей – более старые потом теряются навсегда. Примерно через 15 с после закрытия DBD Fog Scout один раз напомнит, если с последней сверки добавилось 20 или больше раундов. Только с настроенными данными матчей.",
    "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich nie – dann erst nach dem Spiel.":
        "Открывает страницу статистики в браузере; юзерскрипт сохраняет матчи. Пока DBD запущен, она никогда не открывается – только после игры.",
    "{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite öffnen (Übersicht → „Abgleichen …“).":
        "Здесь ещё нет {n} раундов с последней сверки – после игры откройте страницу статистики (Обзор → «Сверить …»).",
    "{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht „Abgleichen …“ klicken, damit das Userscript sie speichert.":
        "На странице статистики ещё нет {n} раундов – она показывает только последние 30. Нажмите «Сверить …» в обзоре, чтобы юзерскрипт их сохранил.",
    "Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet wird“ einschalten.":
        "Страница статистики никогда не открывается, пока запущен Dead by Daylight. После игры ещё раз нажмите «Сверить …» – или включите «Открывать страницу статистики после закрытия DBD» в Настройки → Данные матчей.",
    "Ergebnis von Hand:":
        "Результат вручную:",
    "Gewonnen":
        "Победа",
    "Verloren":
        "Поражение",
    "Als gewonnen zählen":
        "Считать победой",
    "Als verloren zählen":
        "Считать поражением",
    "{n} Runden als gewonnen gezählt.":
        "Раундов засчитано как победа: {n}.",
    "{n} Runden als verloren gezählt.":
        "Раундов засчитано как поражение: {n}.",
    "{n} Runden ohne eigenes Ergebnis.":
        "Раундов без собственного результата: {n}.",
    "Sieg (von Hand)":
        "Победа (вручную)",
    "Niederlage (von Hand)":
        "Поражение (вручную)",
    "{result} (laut Liste)":
        "{result} (по списку)",
    "Als Farming-Gegner":
        "Как фарм-соперник",
    "Nicht mehr Farming-Gegner":
        "Больше не фарм-соперник",
    "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Считает отмеченные раунды победой, пока страница статистики не знает результата, – для серий и «Сегодня». Повторный щелчок отменяет.",
    "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Считает отмеченные раунды поражением, пока страница статистики не знает результата, – для серий и «Сегодня». Повторный щелчок отменяет.",
    "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.":
        "Воспроизводит запись отмеченного раунда в стандартном видеоплеере.",
    "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.":
        "Показывает на вкладке «Раунды» запись раунда, из которого взят этот клип.",
    "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die Aufnahmen bleiben, wo sie sind.":
        "Каждый раунд с отмеченными персонажами считается фарм-раундом – и более старые тоже. Записи остаются на месте.",
    "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen wieder normal, ausser sie sind aus einem anderen Grund Farming.":
        "Отмеченные персонажи больше не считаются фарм-соперниками; их раунды снова обычные, если только они не фарм по другой причине.",
    "Schon ausprobiert?":
        "Уже пробовали?",
    "Ansehen":
        "Посмотреть",
    "Keine Tipps mehr":
        "Больше без подсказок",
    "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.":
        "Открывает место, где эта функция включается и настраивается.",
    "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.":
        "Больше не показывать эту функцию – дальше будет следующая.",
    "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.":
        "Карточка «Уже пробовали?» больше не появится. Все функции остаются на своих местах.",
    "Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, ohne dass Fog Scout eine Taste drückt.":
        "Показывает перки, предметы и аддоны других выживших рядом с их строкой в HUD – прочитано из меню паузы, Fog Scout при этом не нажимает клавиш.",
    "Timer und Haken-Stufen":
        "Таймеры и стадии крюка",
    "Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst und als Killer stehen die Haken-Stufen jedes Survivors darunter.":
        "Четыре отсчёта для Decisive Strike, Borrowed Time и т. п.; по желанию таймер снятия с крюка запускается сам, а за убийцу ниже видны стадии крюка каждого выжившего.",
    "Jede Runde aufnehmen":
        "Записывать каждый раунд",
    "Diagramme im Spiel":
        "Диаграммы в игре",
    "Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt.":
        "Часы погони как в футболе: ваше время против времени соперника, запуск и смена по клавише.",
    "Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips.":
        "Показывает, какие клавиши, кнопки мыши или геймпада нажаты сейчас, – и для записей и клипов.",
    "Notizen je Map und Killer":
        "Заметки к картам и убийцам",
    "Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map erkannt ist.":
        "Несколько строк о карте или убийце, которые в игре стоят под картой, как только карта распознана.",
    "Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus.":
        "Ctrl+F находит страницы, настройки, карты и ваши последние раунды – и сразу выполняет команды.",
    "Map {share} ({right} von {n})":
        "карта {share} ({right} из {n})",
    "Rolle {share} ({right} von {n})":
        "роль {share} ({right} из {n})",
    "Killer {share} ({right} von {n})":
        "убийца {share} ({right} из {n})",
    "Richtig erkannt laut Seite: {list}":
        "Верно распознано по данным страницы: {list}",
    "Rundenergebnis aus der Survivor-Liste mitschreiben":
        "Записывать результат раунда по списку выживших",
    "alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die Stats-Seite es liefert":
        "взгляд на список слева каждые 2 с; показывает результат в «Последних раундах», пока его нет со страницы статистики",
    "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der Liste, nie Namen.":
        "В конце раунда Fog Scout запоминает, какие выжившие по списку слева мертвы или сбежали, и показывает по нему результат раунда («по списку») в «Последних раундах» и в сериях, пока его нет со страницы статистики – она всегда главнее. «Копировать диагностику» сравнивает оба. Только пиксели списка, никогда имена.",
    "Haken":
        "крюк",
    "abgehängt":
        "снят с крюка",
    "am Boden":
        "лежит",
    "Treffer":
        "удар",
    "tot/entkommen":
        "мёртв/сбежал",
    "Chase-Ende":
        "конец погони",
    "Spielereignis":
        "игровое событие",
    "N / Shift+N":
        "N / Shift+N",
    "Zum nächsten / vorigen Spielereignis (Haken, Down …)":
        "К следующему / предыдущему игровому событию (крюк, падение …)",
    "Alle Spielereignisse":
        "Все игровые события",
    "Welche Spielereignisse die Zeitleiste zeigt und N / Shift+N anspringen.":
        "Какие игровые события показывает шкала времени и к каким переходят N / Shift+N.",
    "Beste Serie":
        "Лучшая серия",
    "Aktuelle Serie":
        "Текущая серия",
    "Anzeigen auf":
        "Показывать на",
    "Beim Spiel":
        "Вместе с игрой",
    "Bildschirm 1":
        "Экран 1",
    "Bildschirm 2":
        "Экран 2",
    "Bildschirm 3":
        "Экран 3",
    "Bildschirm 4":
        "Экран 4",
    "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel.":
        "Экран: показывает карту с таймером и строками крупно на другом экране, а не в игре (считаются слева; если DBD сама идёт там или экрана нет, карта остаётся с игрой). Отдельное окно: все элементы находятся в обычном окне, которое можно перемещать и менять по размеру, – в игре тогда ничего не появляется; закройте его, и оверлей вернётся к игре.",
    "Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel.":
        "Оверлей в отдельном окне: карта и все элементы теперь там, а не в игре.",
    "Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel.":
        "Отдельное окно оверлея закрыто – оверлей снова с игрой.",
    "Eigenes Fenster (alle Elemente)":
        "Отдельное окно (все элементы)",
    'Für 1920×1080 (Full HD)':
        'Для 1920×1080 (Full HD)',
    'Für 2560×1440 (2K)':
        'Для 2560×1440 (2K)',
    'Für 3440×1440 (Ultrawide)':
        'Для 3440×1440 (ultrawide)',
    'Für 3840×2160 (4K)':
        'Для 3840×2160 (4K)',
    'Neue Auflösung: passende Vorlage nehmen':
        'Новое разрешение: брать подходящий шаблон',
    'Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete Grösse wird nie überschrieben.':
        'Когда DBD впервые запускается в окне другого типа (16:9 вместо ultrawide, 1080p, 2K или 4K), этот размер начинается с подходящего шаблона «Для …», а не с раскладки предыдущего. Уже настроенный размер никогда не перезаписывается.',
    'DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.':
        'Окно DBD {size}: применён шаблон «{name}» для этого разрешения.',
    'Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon erledigt ist.':
        'Открывает окно, которое шаг за шагом ведёт через это подключение и показывает, что уже сделано.',
    'Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.':
        'Копирует адрес, который нужно указать в «Redirect URIs» в панели Spotify.',
    'Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den Einstellungen – dort steht alles, was sie kann.':
        'Закрывает это окно и переходит к блоку этого подключения в настройках — там всё, что оно умеет.',
    '{name} verbinden':
        'Подключить {name}',
    'Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, während du im Browser bist.':
        'Шаг за шагом: справа видно, что уже сделано. Окно можно оставить открытым, пока вы в браузере.',
    'erledigt':
        'готово',
    'offen':
        'не сделано',
    'Redirect-URI kopieren':
        'Скопировать Redirect URI',
    'Redirect-URI kopiert.':
        'Redirect URI скопирован.',
    'Alle Einstellungen zeigen':
        'Показать все настройки',
    'Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei „Redirect URIs“ genau die Adresse unten eintragen.':
        'В панели разработчика выберите «Create app»: имя любое, API — «Web API», а в «Redirect URIs» — точно адрес ниже.',
    'Die „Client ID“ der App kopieren und hier einfügen.':
        'Скопируйте «Client ID» приложения и вставьте сюда.',
    'Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe.':
        'Подключите Spotify — браузер один раз спросит разрешение.',
    'Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt.':
        'Включите: карточка музыки покажет, что будет дальше.',
    'In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.':
        'В Google Cloud Console создайте проект и включите «YouTube Data API v3».',
    'Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei herunterladen und hier laden.':
        'В разделе «Учётные данные» создайте клиент OAuth типа «Приложение для ПК», скачайте файл JSON и загрузите его здесь.',
    'Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab.':
        'В разделе «Аудитория» опубликуйте приложение — иначе вход истекает каждые 7 дней.',
    'Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe.':
        'Подключите YouTube — браузер один раз спросит разрешение.',
    'Einschalten: neue Clips werden dann von selbst hochgeladen.':
        'Включите: новые клипы будут загружаться сами.',
    'In der {ki_site} einen API-Key anlegen und kopieren.':
        'В {ki_site} создайте API-ключ и скопируйте его.',
    'Den Key hier einfügen und prüfen.':
        'Вставьте ключ сюда и проверьте его.',
    'Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen darf – jedes Häkchen ist eine eigene Stelle.':
        'Нажмите ниже «Показать все настройки» и отметьте в блоке «{ki}», где {ki} может помогать — каждая галочка отвечает за своё место.',
    '{done} von {total} Schritten erledigt':
        'Сделано шагов: {done} из {total}',
    'Alle Schritte erledigt.':
        'Все шаги сделаны.',
    'Unter dem Namen der neuen Datei steht eine Verknüpfung.':
        'Под именем нового файла находится ссылка.',
    'die Datei ist nicht mehr die, die eingereiht wurde':
        'это уже не тот файл, который был поставлен в очередь',
    'der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen':
        'возможно, клип не был вырезан — посмотрите его и поставьте в очередь вручную',
    'die Datei ist inzwischen eine andere':
        'за это время файл стал другим',
    'die Datei liegt nicht im Aufnahmeordner':
        'файл не находится в папке записей',
    'OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende':
        'OBS уже записывает что-то другое – не тронуто, собственная запись уже закончилась',
    'Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. Später noch einmal versuchen.':
        'История сейчас заблокирована – не удалена (полностью). Попробуйте позже.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden.':
        'Не удалось создать копию в {folder}/.',
    'Die Einstellungen konnten nicht gespeichert werden – nichts geändert.':
        'Не удалось сохранить настройки – ничего не изменено.',
    'Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.':
        'Индекс записей сейчас заблокирован – {file} будет добавлен, как только это станет возможно.',
    'Mehr als {n} Untertitel gehen nicht.':
        'Больше {n} субтитров нельзя.',
    'Der gelesene Text ist zu lang.':
        'Прочитанный текст слишком длинный.',
    'Diese Map hat schon {n} eigene Zuordnungen.':
        'У этой карты уже {n} собственных привязок.',
    'Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden nicht aufgenommen.':
        'Диск для записей не читается – подключите его заново. До этого матчи не записываются.',
    'Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen.':
        'Диск для записей почти заполнен – матчи не записываются.',
    '{n} Runden in Folge wurden nicht aufgenommen: {why}':
        'Матчей подряд без записи: {n}. Причина: {why}',
    'Die Runde wurde nicht aufgenommen: {why}':
        'Матч не записан: {why}',
    'Aufnahme-Laufwerk nicht lesbar':
        'Диск для записей не читается',
    'Aufnahme-Laufwerk fast voll':
        'Диск для записей почти заполнен',
    'OBS hat die Aufnahme nicht gestartet':
        'OBS не начал запись',
    'OBS hat die Aufnahme vor dem Rundenende beendet':
        'OBS завершил запись до конца матча',
    'OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles.':
        'OBS больше не записывает – остаток этого матча или весь матч отсутствует.',
    'Aufnahme-Laufwerk nicht lesbar – nichts gestartet':
        'Диск для записей не читается – ничего не запущено',
    'Runde nicht aufgenommen':
        'Матч не записан',
    'Platte nicht lesbar':
        'Диск не читается',
    '{n} Runden fehlen':
        'нет матчей: {n}',
    'letzte Runde fehlt':
        'нет последнего матча',
    '{n} nicht aufgenommen':
        'не записано: {n}',
    'Du':
        'Вы',
    'Erster Treffer':
        'Первый удар',
    'Erster Down':
        'Первое падение',
    'Erster Haken':
        'Первый крюк',
    '{n} erkannt':
        'распознано: {n}',
    'Chase-Uhr':
        'Таймер погони',
    'Rundenbericht':
        'Отчёт о раунде',
    'Von dieser Runde sind nur die Punkte bekannt.':
        'Об этом раунде известны только очки.',
    '‹ Ältere Runde':
        '‹ Более ранний раунд',
    'Neuere Runde ›':
        'Более поздний раунд ›',
    'In dieser Auswahl ist keine Runde mit Verlauf.':
        'В этой выборке нет раундов с хронологией.',
    'Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.':
        'Щелчок по шкале времени или двойной щелчок по строке переходит к этому месту записи.',
    'Zeit':
        'Время',
    'Ereignis':
        'Событие',
    'Wer':
        'Кто',
    'Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung.':
        'Это место в записи неизвестно – она откроется без перехода.',
    'Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr Punkte.':
        'Во время раунда Fog Scout читает события из списка выживших, а очки – из сообщений справа вверху. Нераспознанного здесь нет; без идущей записи время точно примерно до 2 секунд. У фарм-раундов и раундов до версии 1.57.145 хронологии нет. Красная полоса показывает время на крюке, более высокая черта – больше очков.',
    'Verlauf der Runde':
        'Ход раунда',
    'Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein Klick springt in die Aufnahme.':
        'Показывает раунд на шкале времени: удары, падения, крюки, спасения и очки. Щелчок переходит к этому месту записи.',
    'Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.':
        'Показывает предыдущий раунд выборки, у которого есть хронология.',
    'Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.':
        'Показывает следующий раунд выборки, у которого есть хронология.',
    'Zeitfenster':
        'Промежуток времени',
    'Suche läuft …':
        'Идёт поиск …',
    'Szenen: {n} · Aufnahmen: {k}':
        'Сцен: {n} · записей: {k}',
    '{n} durchsucht':
        'просмотрено: {n}',
    'mindestens {n}×':
        'не менее {n}×',
    'innerhalb {n} s':
        'в течение {n} с',
    'Szene ansehen':
        'Смотреть сцену',
    'Stelle':
        'Место',
    'Szene':
        'Сцена',
    'Suche fehlgeschlagen – Details in fogscout.log':
        'Поиск не удался – подробности в fogscout.log',
    '{n}× {what} in {s} s':
        '{n}× {what} за {s} с',
    'die neuesten {n} gezeigt':
        'показаны последние {n}',
    '{n} ohne Ereignisse':
        'без событий: {n}',
    'Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 haben keine Ereignisse. Die Suche erstellt keine Clips.':
        'Поиск идёт по событиям, которые Fog Scout прочитал из списка выживших во время записи. Что тогда не было распознано, найти нельзя. Все выжившие считаются вместе. У записей до версии 1.57.135 событий нет. Поиск не создаёт клипы.',
    'Szenen':
        'Сцены',
    'Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.':
        'Открывает запись за несколько секунд до выбранной сцены.',
    'Im Video zeigen:':
        'Показывать в видео:',
    'Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.':
        'Выключено: элемент виден только в игре, но не в записи. Действует сразу, даже во время записи. Сведения внутри карты относятся к карте.',
    'In dieser Auswahl ist keine Killer-Runde mit Verlauf.':
        'В этой выборке нет раундов за убийцу с хронологией.',
    'Deine letzten {n} Runden (davor): {times}':
        'Ваши последние {n} раундов (до этого): {times}',
    'Median, {n} Runden · meist {low}–{high}':
        'Медиана, раундов: {n} · обычно {low}–{high}',
    'Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.':
        'Убийц и карт, у которых меньше {n} раундов, в таблицах нет.',
    'Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version 1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die fragliche Zeit nicht mit.':
        'Время от баннера карты, только обычные раунды за убийцу с хронологией (с версии 1.57.145). Медиана означает: половина раундов была быстрее, другая половина – медленнее; отдельные очень долгие раунды её не искажают. Если Fog Scout что-то пропустил в раунде (крюк без падения перед ним), сомнительное время не учитывается.',
    'Aus der YouTube-Warteschlange nehmen':
        'Убрать из очереди YouTube',
    'YouTube: aus der Warteschlange genommen – {file}':
        'YouTube: убрано из очереди – {file}',
    'Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die Dateien in einen normalen Ordner an dieser Stelle legen.':
        'Папка данных {folder} — это ссылка на другую папку. Fog Scout работает с правами администратора и поэтому не пишет в неё.\n\nУдалите ссылку и поместите файлы в обычную папку на этом месте.',
    'Die alte Autostart-Aufgabe entfernt nur das Setup oder ein Administrator.':
        'Старое задание автозапуска может удалить только установщик или администратор.',
    'Festlegen, in welchen Regionen DBD Matches sucht':
        'Выбор регионов, в которых DBD ищет матчи',
    'Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.':
        'На страницу «Сервер»: выбор регионов, в которых DBD ищет матчи.',
    'PC und Server':
        'ПК и сервер',
    'Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den Spielserver nicht mehr.':
        'Регион и пинг взяты из более старых раундов — с версии 1.57.196 Fog Scout больше не измеряет игровой сервер.',
    'Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte.':
        'Ярлыки созданы — Fog Scout запускается без прав администратора.',
    'alle erlaubt':
        'разрешены все',
    '{free} von {total} erlaubt':
        'разрешено {free} из {total}',
    'Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl.':
        'В этой выборке нет раундов с пингом или сбоями и результатом со страницы статистики.',
    'Installiert wird nie, solange DBD läuft. „Automatisch“ startet das nicht signierte Setup von selbst – nur Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus demselben Release: Sie erkennt beschädigte Downloads, kein übernommenes Projekt.':
        'Пока DBD запущена, ничего не устанавливается. В автоматическом режиме неподписанный установщик запускается сам — только Windows ещё запросит права администратора. Контрольная сумма (SHA-256) берётся из того же выпуска: она выявляет повреждённые загрузки, но не взломанный проект.',
    'Startet das Programm bei der Anmeldung im Infobereich.':
        'Запускает программу в области уведомлений при входе в систему.',
    'Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.':
        'Когда DBD запускается, а OBS недоступен, программа один раз запускает OBS свёрнутым в область уведомлений — только если не открыто ни одно окно OBS. OBS остаётся открытым после закрытия DBD.',
    'Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. Ergebnis laut Stats-Seite.':
        'Пинг = медиана до региона сервера за раунд, сбои = пропуски в приёме от игрового сервера — и то и другое только в раундах до версии 1.57.195. Результат — по странице статистики.',
    'Höchstens {n} auf einmal. Die Werte kommen aus dem, was Fog Scout ohnehin misst (Systemwerte, deine Runden und Match-Daten, Punkte, Bloodpoints) – nichts Neues aus dem Spiel, nichts wird gesendet. Zu sehen, solange die Karte zu sehen ist; FPS nur mit HWiNFO.':
        'Не больше {n} сразу. Значения берутся из того, что Fog Scout и так измеряет (системные значения, ваши раунды и данные матчей, очки, очки крови) – ничего нового из игры, ничего не отправляется. Видны, пока видна карта; FPS только с HWiNFO.',
    'Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …':
        'До шести маленьких диаграмм в полосе: очки, убийства за сегодня, последние десять раундов, FPS …',
    '{k} als Killer · {s} als Survivor': '{k} за убийцу · {s} за выжившего',
    '{n} Runden · {four}× 4K': 'Раунды: {n} · {four}× 4K',
    'noch kein Ergebnis': 'результатов пока нет',
    'Killer auf dieser Map': 'Убийцы на этой карте',
    'Noch keine Runde auf dieser Map gespielt.': 'На этой карте ещё не сыграно ни одного раунда.',
    'zuletzt am {date}': 'последний раз {date}',
    'Carbon – am genauesten, fast dreimal so teuer wie Helium':
        'Carbon — самая точная, почти втрое дороже Helium',
    'Helium – empfohlen':
        'Helium — рекомендуется',
    'Flash-Lite – am günstigsten':
        'Flash-Lite — самая дешёвая',
    '{ki}: Das sieht nicht wie ein API-Key aus.':
        '{ki}: это не похоже на ключ API.',
    'Abrechnung ist aktiv, ich bin 18 oder älter':
        'Оплата включена, и мне есть 18 лет',
    'Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'Только с платным API-ключом: он должен принадлежать проекту Google с включённой оплатой, и вам должно быть не менее 18 лет. Fog Scout не может проверить, включена ли оплата. То, что вы отметите в этом блоке, будет отправляться в {company} ({host}): ваши вопросы и пожелания, монтаж и значения вашей статистики в виде чисел, а там, где вы разрешили изображения, — изображения, на которых могут быть видны имена игроков. Отправка происходит только по вашему щелчку, с вашим собственным API-ключом и за ваш счёт.',
    # FSC-0016: the choice of the AI service
    'Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.':
        'Gemini — только с платным API-ключом (проект Google с включённой оплатой) и с 18 лет.',
    'KI-Dienst':
        'Сервис ИИ',
    'Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine Kosten.':
        'Действует для всех функций в этом блоке. У каждого сервиса свой API-ключ, своя модель и свои расходы.',
    '{name} benutzen?':
        'Использовать {name}?',
    'Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'То, что вы отметите в этом блоке, будет отправляться в {company} ({host}): ваши вопросы и пожелания, монтаж и значения вашей статистики в виде чисел, а там, где вы разрешили изображения, — изображения, на которых могут быть видны имена игроков. Отправка происходит только по вашему щелчку, с вашим собственным API-ключом и за ваш счёт.',
    'Einverstanden':
        'Согласен',
    'Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, bis du ihn dort widerrufst.':
        'Удалить сохранённый API-ключ для {ki}? У провайдера он остаётся действительным, пока вы не отзовёте его там.',
    '{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen.':
        '{ki}: нет доступной модели по той же или меньшей цене — остановлено, чтобы не использовать более дорогую. Другую модель можно выбрать в «Настройки → Подключения».',
    '{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → Verbindungen „Key prüfen“ klicken.':
        '{ki}: сначала подтвердите, куда отправляются вопросы и изображения, — нажмите «Проверить ключ» в «Настройки → Подключения».',
    'Astra – am genauesten, viermal so teuer wie Sol':
        'Astra — самая точная, вчетверо дороже Sol',
    'Sol – empfohlen':
        'Sol — рекомендуется',
    'Terra – halber Preis von Sol':
        'Terra — вдвое дешевле Sol',
    'Luna – am günstigsten':
        'Luna — самая дешёвая',
    '{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste gefragt.':
        '{ki}: несколько моделей больше недоступны — попробуйте ещё раз, тогда будет запрошена следующая.',
    'Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert wird. Speichern lässt Fog Scout nie zu.':
        'Google не принял указание «не сохранять» — остановлено, чтобы там ничего не сохранялось. Fog Scout никогда не разрешает сохранение.',
    'Neustart nötig':
        'Нужен перезапуск',
    'nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden':
        'не сохранён – не удалось записать настройки, ключ действует до выхода',
    'Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der neue Key bleibt.':
        'Удалённый прежний ключ может ещё оставаться в файле на этом ПК – «Удалить ключ» попробует снова, новый ключ останется.',
    'Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast.':
        'Здесь другой кадр: ответ {ki} относится только к тому, о котором вы спрашивали.',
    'Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie nicht.':
        'Внимание: «Применять при сохранении» выключено – проверка шла с областями цензуры, а экспорт их не скрывает.',
    'Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export ist die Stelle ausserhalb ihrer Zeit zu sehen.':
        'Внимание: областей цензуры, действующих не весь монтаж: {n} – при проверке они были скрыты всё время, а в экспорте это место видно вне их времени.',
    'KI-Karte nach dem Ersetzen der Einstellungen':
        'Карточка ИИ после замены настроек',
    'Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.':
        'Без запросов к модели с неизвестной ценой: {n} в этом сеансе, {m} в этом месяце.',
    '{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten.':
        '{ki}: настройки заменены — сначала перезапустите Fog Scout.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch einmal fragen.':
        'Тем временем изменились ИИ-сервис, ключ или разрешение — результат больше не действителен. Спросите ещё раз.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch einmal fragen.':
        'Тем временем изменились ИИ-сервис, ключ или разрешение — ничего из этого не использовано. Спросите ещё раз.',
    '{model} – Preis unbekannt':
        '{model} — цена неизвестна',
    'Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter „Modell“ selbst wählen.':
        'Более новая модель: {model} (цена неизвестна — сама не используется). Её можно выбрать вручную в поле «Модель».',
    'unbekannt':
        'неизвестно',
    'Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der {ki_site}.':
        'Стоимость: неизвестна — Fog Scout не знает цену {model}. Счета — в {ki_site}.',
    'Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.':
        'Без запросов к модели с неизвестной ценой ({n}).',
    '{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.':
        '{ki}: ключ здесь удалён, но сохранить настройки не удалось — он может ещё оставаться в файле на этом ПК. Нажмите «Удалить ключ» ещё раз.',
    "Nicht gespeichert – der bisherige Key gilt weiter.":
        "Не сохранено — действует прежний ключ.",
    # FSC-0012: back and forward between the pages
    'Vorwärts':
        'Вперёд',
    'Seite zurück':
        'Страница назад',
    'Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).':
        'Назад к предыдущей странице и разделу (Alt+← или кнопка «Назад» на мыши).',
    'Seite vor':
        'Страница вперёд',
    'Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).':
        'Снова вперёд после возврата (Alt+→ или кнопка «Вперёд» на мыши).',
    # FSC-0045
    'Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe jede Zeichnung vor dem Export.':
        'В этом проекте есть зум и рисунки. Прежние версии показывали рисунки не на том месте. Проверьте каждый рисунок перед экспортом.',
    'Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.':
        'Предложения относятся к {file} — принять их можно только на кадре этой записи.',
    'Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe jeden Kasten vor dem Export.':
        'В этом проекте есть зум и области цензуры. Прежние версии показывали эти области не на том месте. Проверьте каждую область перед экспортом.',
    'Erneut auf YouTube hochladen …':
        'Загрузить на YouTube ещё раз …',
    'Erneut auf YouTube hochladen':
        'Загрузить на YouTube ещё раз',
    'Hochladen':
        'Загрузить',
    '{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.':
        'Загрузить {file} ещё раз?\n\nСтарое видео останется на YouTube, если оно ещё там. Загрузка учитывается в дневном лимите. Когда она завершится, ссылка здесь будет вести на новое видео.',
    'Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton hochladen“ so, wie sie jetzt sind.':
        'Пока загрузки на YouTube ожидают, выбор звука для мгновенных клипов и «Загружать только слышимый звук» остаются такими, как сейчас.',
    'Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch':
        'очередь не сохранена ({error}) — пока это не удастся, ничего не загружается',
    'Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch':
        'очередь не читается ({error}) — пока это не удастся, ничего не загружается',
    'YouTube: {why}':
        'YouTube: {why}',
    'YouTube nimmt keine Daten mehr an':
        'YouTube больше не принимает данные',
    'YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen':
        'YouTube: одно видео, возможно, уже загружено — проверьте на YouTube',
    'wartet auf deine Antwort':
        'ожидание вашего ответа',
    'YouTube bestätigt den Upload nicht':
        'YouTube не подтверждает загрузку',
    'die Datei ist gerade nicht lesbar':
        'файл сейчас не читается',
    'der Aufnahme-Index ist gerade nicht lesbar':
        'индекс записей сейчас не читается',
    'wartet auf den YouTube-Upload oder ist in einem Editor offen':
        'ожидает загрузки на YouTube или открыт в редакторе',
    'die Warteschlange ist gerade nicht lesbar':
        'очередь сейчас не читается',
    'Tageskontingent aufgebraucht':
        'дневная квота исчерпана',
    'YouTube: nicht herausgenommen – {file}: {why}':
        'YouTube: не убрано из очереди — {file}: {why}',
    'YouTube: nicht eingereiht – {file}: {why}':
        'YouTube: не поставлено в очередь — {file}: {why}',
    'Wartende YouTube-Uploads':
        'Ожидающие загрузки на YouTube',
    'Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen gewählt ist. „Nicht hochladen“ nimmt sie aus der Warteschlange, die Dateien bleiben.':
        'Ещё ожидают прежние загрузки ({n}):\n\n{files}\n\nЗагрузить их на YouTube? До вашего ответа ни одна из них не загружается. Для звука действует то, что сейчас выбрано в настройках. «Не загружать» убирает их из очереди, файлы остаются.',
    '… und {n} weitere':
        '… и ещё {n}',
    'Nicht hochladen':
        'Не загружать',
    'YouTube: {n} Uploads von früher aus der Warteschlange genommen.':
        'YouTube: прежних загрузок убрано из очереди: {n}.',
    'YouTube: {n} Uploads von früher freigegeben.':
        'YouTube: прежних загрузок разрешено: {n}.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.':
        'YouTube: это ещё не сохранено. Если Fog Scout закроется раньше, {file} не будет загружен.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start wieder in der Warteschlange.':
        'YouTube: это ещё не сохранено. Если Fog Scout закроется раньше, при следующем запуске {file} снова будет в очереди.',
    'YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als {file} daneben.':
        'YouTube: очередь загрузок не удалось прочитать, она начинается пустой. Старый файл сохранён рядом как {file}.',
    'YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout das Video nicht noch einmal hoch.':
        'YouTube: {file}, возможно, уже загружен — проверьте на YouTube. Сам Fog Scout это видео повторно не загружает.',
    'YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob ihre Uploads hochgehen.':
        'YouTube: не удалось очистить очередь. При следующем запуске Fog Scout спросит, загружать ли видео из неё.',
    'In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.':
        'Звук в {files} нельзя разделить. Выключено, но там, возможно, всё ещё слышно: {sources}.',
    'Trotzdem exportieren':
        'Всё равно экспортировать',
    'Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.':
        'Одна звуковая дорожка: здесь есть и «{source}», хотя обычно вы это отключаете.',
    'Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.':
        'Нет отдельной дорожки в {files}, поэтому оттуда не попадёт в клип: {sources}.',
    '{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, auch was für diesen Clip ausgeschaltet war.':
        '{files}: без звука, потому что его не удалось надёжно разделить. При экспорте он снова будет слышен, включая то, что было выключено для этого клипа.',
    'Ohne diesen Ton exportieren':
        'Экспортировать без этого звука',
    'Exportiert den Clip, die genannten Quellen fehlen darin.':
        'Экспортирует клип; указанных источников в нём не будет.',
    'Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'Они без звука: выбранный для клипов звук нельзя надёжно отделить – его можно вернуть в редакторе.',
    'Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'Они без звука: ни одного из выбранных для клипов источников нет в этой записи отдельно.',
    'Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'Мгновенный клип без звука: выбранный звук нельзя надёжно отделить – его можно вернуть в редакторе.',
    'YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand.':
        'YouTube: мгновенный клип без звука не загружается сам, только вручную.',
    'Als neue Vorlage speichern':
        'Сохранить как новый шаблон',
    'Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.':
        'Сохраняет положение и размер всех элементов как новый шаблон под введённым именем – затем его можно выбрать вверху в «Шаблон». Если имя уже занято, Fog Scout спросит, прежде чем заменить старый шаблон.',
    'Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie sind. Ohne diesen Klick ändert sich eine Vorlage nie.':
        'Записывает текущее расположение – положение и размер всех элементов – в выбранный свой шаблон, после подтверждения. Только для своих шаблонов: встроенные остаются как есть. Без этого нажатия шаблон никогда не меняется.',
    'Vorlage speichern':
        'Сохранить шаблон',
    'Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, geht verloren.':
        'Перезаписать шаблон «{name}» текущим расположением? Его прежнее содержимое будет потеряно.',
    'Überschreiben':
        'Перезаписать',
    'Layout für {size}, automatisch geladen':
        'Раскладка для {size}, загружена автоматически',
    'Vorlage: {name}':
        'Шаблон: {name}',
    'Keine Vorlage angewendet':
        'Шаблон не применён',
    'gespeichert':
        'сохранён',
    'geändert, nicht gespeichert':
        'изменён, не сохранён',
    'geändert':
        'изменён',
    'angewendet':
        'применён',
    'automatisch angewendet':
        'применён автоматически',
    'Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein.':
        'Шаблон никогда не меняется сам – только «Сохранить» записывает в него текущее расположение.',
    'Gemerkte Fenstergrössen: {n}':
        'Запомнено размеров окна: {n}',
    'Ausrichtung':
        'Ориентация',
    'Quer (nebeneinander)':
        'Горизонтально (рядом)',
    'Hoch (untereinander)':
        'Вертикально (друг под другом)',
    # FSC-0088
    "Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.":
        "Рядом с изображением игры здесь нет чёрной полосы: на этом месте системные данные не видны. Выберите «Прямо над картой» или «Своя позиция».",
    "ohne schwarzen Rand nicht zu sehen – Platz wählen":
        "не видно без чёрной полосы – выберите место",
    "Leiste (eine Zeile oben)": "Полоса (одна строка сверху)",   # FSC-0089
    "Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin.":
        "Полоса стоит сверху посередине. «Своя позиция» ставит её в другое место.",
    "Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.": "Ничего не удалено: файла {file} больше нет или теперь это другой файл.",
    # FSC-0080: the column on the right of the big editor
    "Text & Zoom": "Текст и зум",
    "Mehr": "Ещё",
    "Namen und anderes im Bild verdecken": "Скрыть имена и другое на картинке",
    "Text, Pfeile und Formen, dazu die Kamerafahrt": "Текст, стрелки и фигуры, а также движение камеры",
    "Tonquellen und Musik": "Источники звука и музыка",
    "Alle übrigen Funktionen": "Все остальные функции",
    "Tempo und rückwärts": "Скорость и обратный ход",
    "Helligkeit und Farbe": "Яркость и цвет",
    "Ausschnitt und Blenden": "Кадрирование и переходы",
    "Mehr Material": "Ещё материал",
    "Eingaben einblenden": "Показать нажатия",
    "Finden": "Поиск",
    "Marken und Momente": "Метки и моменты",
    "KI und Vorlagen": "ИИ и шаблоны",
    "Ausgabe": "Вывод",
    "Short mit Untertiteln": "Short с субтитрами",
    "Format und Qualität": "Формат и качество",
    "Einen Clip auf der Zeitleiste anklicken.": "Щёлкните клип на шкале времени.",
    "Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben.": "Для этой записи нет записанных нажатий.",
    "Diese Regler gelten für das Format „Short / TikTok (9:16)“.": "Эти настройки относятся к формату «Short / TikTok (9:16)».",
    "Format „Short / TikTok (9:16)“ einstellen": "Выбрать «Short / TikTok (9:16)»",
    "Funktion suchen": "Найти функцию",
    "Funktion suchen …": "Найти функцию …",
    "Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F).": "Находит любую функцию справа, в том числе по другим словам (Ctrl+F).",
    "Oben anheften: eigener Knopf unter den vier": "Закрепить сверху: своя кнопка под четырьмя",
    "Oben nicht mehr anheften": "Открепить",
    "Höchstens zwei – zuerst eine andere Nadel lösen.": "Не больше двух — сначала открепите другую.",
    "Marken": "Метки",
    "KI": "ИИ",
    "Short": "Short",
    "Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück).": "Удаляет все области этого клипа (Ctrl+Z вернёт их).",
    "Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“.":
        "Формат остаётся «Short / TikTok (9:16)» – изменить можно в «Формат и качество».",
    "Gilt für Clip {n}.": "Относится к клипу {n}.",
    "Gilt für den Clip unter dem Abspielkopf.": "Относится к клипу под указателем воспроизведения.",
    "Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.": "Результат запроса к {ki}: «Ещё» → «ИИ и шаблоны».",
    "Vorher prüfen lassen: KI und Vorlagen …": "Сначала проверить: ИИ и шаблоны …",
    "Zensur-Kästen aus der Vorschau übernommen: {n}.": "Области цензуры взяты из предпросмотра: {n}.",
    "Bild als Foto speichern": "Сохранить кадр как фото",
    "Bereich herausgeschnitten.": "Диапазон вырезан.",
    "Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben.": "Это был бы весь монтаж – хотя бы один фрагмент должен остаться.",
    "Der Bereich ist zu kurz.": "Диапазон слишком короткий.",
    "Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür.": "У диапазона уже эта скорость, или он для неё слишком короткий.",
    "Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern.": "Отметить диапазон: протяните по шкале времени (можно и с Shift, без этой кнопки). Затем вырежьте его, оставьте только его или измените его скорость.",
    "Nur das behalten": "Оставить только это",
    "Nur der Bereich ist geblieben.": "Остался только диапазон.",
    "Rausschneiden": "Вырезать",
    "Tempo des Bereichs geändert.": "Скорость диапазона изменена.",
    "Tempo ändern": "Изменить скорость",
    "Untertitel darin, die mit weg sind: {n}.": "Субтитры внутри него тоже удалены: {n}.",
    "gekürzt, wird darum genau geschnitten: Speichern dauert länger": "укорочено, поэтому режется точно: сохранение займёт больше времени",
    "Über die Zeitleiste ziehen, um einen Bereich zu markieren.": "Протяните по шкале времени, чтобы отметить диапазон.",
    "Bereich|Zeitleiste": "Диапазон",
    "Nur hier zensieren": "Скрыть только здесь",
    "Neuen Kasten aufziehen oder „Namen“: Er gilt nur von {a} bis {b} im Clip.": "Нарисуйте новую область или нажмите «Имена»: она действует только с {a} до {b} в клипе.",
    "Zensiert nur von {a} bis {b} im Clip.": "Скрыто только с {a} до {b} в клипе.",
    "{n} Kästen, einer je Stelle – einzeln verschieben.": "Областей: {n}, по одной на каждое место – двигайте их по отдельности.",
    "Dieser Kasten ist schon da und gilt überall.": "Эта область уже есть и действует везде.",
    "Hier einfügen": "Вставить сюда",
    "Zensurkasten": "Область цензуры",
    "1 Bild zurück": "1 кадр назад",
    "1 Bild vor": "1 кадр вперёд",
    "Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt.":
        "Перетащите запись из библиотеки слева на шкалу времени: она добавится в конец.",
    "Montage": "Монтаж",
    "Weitere Aufnahmen (Montage)": "Другие записи (монтаж)",
    "Zeichen auf der Zeitleiste": "Знаки на шкале времени",
    "Zeichen auf der Zeitleiste erklären, ein/aus.": "Пояснения к знакам на шкале времени, вкл./выкл.",
    "{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.":
        "Найдено мест с текстом: {n} — принять или отклонить можно в «Цензура».",
    # FSC-0096
    'Kontakt':
        'Контакты',
    'Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.':
        'Вопросы, ошибки и идеи: в Discord пользователю {name} или на GitHub.',
    'Namen kopieren':
        'Копировать имя',
    'Discord-Profil öffnen':
        'Открыть профиль Discord',
    'Fehler melden':
        'Сообщить об ошибке',
    'Idee oder Feedback':
        'Идея или отзыв',
    'Feedback auf GitHub':
        'Отзывы на GitHub',
    'Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto.':
        'Открывает форму в браузере. Для неё нужна учётная запись GitHub.',
    'Kopiert: {name}':
        'Скопировано: {name}',
    'Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.':
        'Копирует имя в Discord. В Discord вставьте его в «Добавить друга».',
    'Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.':
        'Открывает профиль Discord в браузере. Там нужно войти в Discord.',
    'Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus „Diagnose kopieren“ (Seite Log) hilft beim Suchen.':
        'Открывает в браузере форму GitHub для ошибок. Сам Fog Scout ничего не отправляет. Текст из «Копировать диагностику» (страница «Журнал») помогает найти причину.',
    'Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.':
        'Открывает в браузере форму GitHub для идей и отзывов. Сам Fog Scout ничего не отправляет.',
    'Diese Aufnahme hat keinen Ton.':
        'В этой записи нет звука.',
    'Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil.':
        'Для этого в OBS: Настройки → Вывод → Режим вывода «Расширенный» → вкладка «Запись» → отметьте аудиодорожки 1–5. Программа проверяет это при запуске DBD и сообщает на странице «Записи»; в профиле OBS она ничего не меняет.',
    'Aufnehmen mit:':
        'Записывать с помощью:',
    'Fog Scout (ohne OBS)':
        'Fog Scout (без OBS)',
    'neu':
        'новое',
    'Fog Scout nimmt selbst auf':
        'Fog Scout записывает сам',
    'Verstanden, einschalten':
        'Понятно, включить',
    'Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest.':
        'Записываются окно Dead by Daylight и всё, что воспроизводит ваш ПК, включая музыку. Только звук игры записывается, если затем включить «DBD» в разделе «Звук».',
    'Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch einverstanden sind, sonst kann es strafbar sein.':
        'Голоса: приложение Discord не записывается, пока вы его не включите. Если оно запустится уже во время записи, кого-то может быть слышно недолго. Discord в браузере, TeamSpeak и подобные программы попадают в запись всегда. Записывайте, только если согласны все участники разговора, иначе это может быть наказуемо.',
    'Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht.':
        'Изображение: выберите в DBD «Оконный полноэкранный». В настоящем полноэкранном режиме это не работает.',
    'Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. Es löscht das selbst wieder.':
        'Для F8 и предзаписи Fog Scout постоянно пишет в папку записей, пока запущен DBD – временно примерно до 3,3 ГБ. Затем он сам это удаляет.',
    'Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt.':
        'Видео остаются в вашей папке. Загружается что-то, только если вы пользуетесь YouTube.',
    'Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.':
        'Для клипов был выбран только звук игры. Здесь для этого есть «DBD» в разделе «Звук». Со звуком ПК: галочка в разделе «Клипы».',
    'Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Звук приложения Discord на отдельной дорожке. Все участники разговора должны согласиться на запись.',
    "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Ваш микрофон на отдельной дорожке. Все участники разговора должны согласиться на запись.",
    "Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. Der PC-Ton kommt von allen Ausgabegeräten.":
        "Выключение действует сразу, включение – со следующей записи. Звук ПК берётся со всех устройств вывода.",
    'Nur das DBD-Fenster, ohne Overlay.':
        'Только окно DBD, без оверлея.',
    'Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen Programmen sein.':
        'Звук ПК в мгновенном клипе и при загрузке раунда. В нём могут быть и музыка, и голоса из других программ.',
    'Sekunden vor der Runde mitspeichern':
        'Сохранять секунды перед раундом',
    'Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\nNur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.':
        'Fog Scout сам записывает окно DBD, начинает и останавливает запись в каждом раунде. OBS для этого не нужен.\nТолько с OBS: смена сцен, оверлей в видео, настройка качества, источники звука отдельных других программ и запуск OBS вместе с игрой.',
    'Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.':
        'Записывает только окно DBD. В DBD должен быть выбран «Оконный полноэкранный».',
    'Während einer Aufnahme lässt sich das nicht umstellen.':
        'Во время записи это изменить нельзя.',
    'Gilt ab der nächsten Aufnahme.':
        'Действует со следующей записи.',
    'Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es dafür nicht.':
        'Fog Scout начинает запись на экране загрузки или при баннере карты и останавливает её, когда распознан конец раунда. OBS для этого не нужен.',
    'Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.':
        'Начало раунда попадает в запись, даже если она начинается только при баннере карты. Для этого Fog Scout постоянно пишет в папку записей, пока запущен DBD, и сам удаляет ненужное.',
    'Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme verschoben und gelöscht.':
        'С каждой записью: зажатые во время раунда клавиши попадают в маленький файл рядом с записью — редактор клипов показывает их как дорожку и может впечатать карточку в видео. Файл перемещается и удаляется вместе с записью.',
    'Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.':
        'Если DBD работает в маленьком окне (картинка меньше 1920×1080 или уже, чем 16:9), программа ничего не показывает в игре — как главный переключатель. Распознавание карты, статистика и записи продолжаются. Когда окно снова большое, оверлей возвращается сам. Если DBD занимает весь экран, оверлей остаётся.',
    'Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das Programm den Ordner trotzdem.':
        'Папка, куда сохраняются раунды — например, на внешнем диске. Запоминается диск, а не его буква: если у диска сменится буква, программа всё равно найдёт папку.',
    'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.':
        'Баннер карты появляется через несколько секунд после появления в игре. С этим флажком запись начинается, как только после лобби появляется экран загрузки — без лобби, с появлением. Баннер потом даёт записи имя. Если после загрузки баннера нет 3 минуты, запись заканчивается и называется «Неизвестная карта». Если загрузка возвращает в лобби, запись получает имя «Матч не начался».',
    'Fog Scout zeigt nur, welche dieser Tasten gerade gedrückt sind: W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad (Knöpfe, Trigger, Sticks). Gelesen wird nur während einer Runde und nur, solange DBD das aktive Fenster ist – Tippen in anderen Programmen sieht Fog Scout nie. Nichts davon wird geloggt oder gesendet, und nichts geht an das Spiel; mit „Eingaben mit der Aufnahme speichern“ liegen die Tasten einer Runde als Datei neben ihrer Aufnahme (für den Clip-Editor). Eine offizielle Freigabe von Behaviour gibt es für solche Anzeigen nicht; sie geben keinen Spielvorteil.':
        'Fog Scout только показывает, какие из этих клавиш сейчас зажаты: W, A, S, D, Q, E, R, пробел, Shift, Ctrl, кнопки мыши и геймпад (кнопки, триггеры, стики). Они считываются только во время раунда и только пока DBD — активное окно; Fog Scout никогда не видит ввод текста в других программах. Ничего из этого не записывается в журнал и не отправляется, и ничего не передаётся в игру; с «Сохранять ввод вместе с записью» клавиши раунда сохраняются в файл рядом с его записью (для редактора клипов). Официального одобрения таких показов от Behaviour нет; преимущества в игре они не дают.',
    'Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.':
        'Кроме слышимого звука, в записях и мгновенных клипах каждый источник лежит ещё раз на своей дорожке, даже отключённый. Вкл.: загружается не больше одной звуковой дорожки. Для клипов это звук, который вы слышите при воспроизведении (никакого, если вы отключили все источники), для раундов — микс источников, отмеченных для мгновенных клипов. Discord и микрофон есть в ней, если вы выбрали их для этого. Если точно не известно, какой источник где лежит, например в раундах и клипах версий до 1.61 или вскоре после изменения звука в OBS, загрузки не будет, и Fog Scout сообщит об этом. Fog Scout исходит из дорожек, о которых сообщалось при записи, сам звук он не проверяет. Ваш файл не меняется, созданная для этого копия удаляется после загрузки. Выкл.: файл загружается со всеми звуковыми дорожками.',
    'Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und räumt alte Aufnahmen nach Grösse auf.':
        'С OBS или без него Fog Scout записывает каждый раунд, называет файл по карте и убийце, ставит метки по F8 и убирает старые записи по размеру.',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        'В ваших записях могут быть слышны и другие люди — через Discord, микрофон или звук ПК. Пожалуйста, предупредите их заранее и записывайте, только если согласны все участники разговора; во многих странах это обязательно. То же касается мгновенных клипов (F8) и загрузок на YouTube.',
    'Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Как убрать Discord: он записан на отдельной дорожке. Выключите его в редакторе клипов и сохраните заново — новый файл будет без Discord. Сама запись и мгновенный клип сохраняют звук. Что из этого попадает на YouTube, задаётся в «Настройки → Подключения → YouTube».',
    'Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.':
        'В звуке ПК и в фоне могут быть музыка и голоса из других программ. Права на музыку могут принадлежать другим.',
    'Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Звук вашего микрофона в мгновенном клипе. Все участники разговора должны согласиться на запись.',
    'F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8 сохраняет последние секунды как MP4 в папку «Clips» — изображение не перекодируется, это занимает секунды. Дорожка 1 — микс звука, выбранный ниже (играет везде), за ней идут выбранные источники по отдельности для редактора клипов. Для этого Fog Scout постоянно пишет в папку записей, пока запущен DBD, и сам удаляет ненужное. Метку в записи раунда F8 по-прежнему ставит.',
    'PC-Ton':
        'Звук ПК',
    'Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'Всё остальное, что воспроизводит ПК, на отдельной звуковой дорожке, без DBD и приложения Discord. В том числе музыка, браузер и другие голосовые программы.',
    'Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen.':
        'В записи нет фона: Windows его не отдаёт, или открыты две программы Discord.',
    'Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf.':
        'В записи нет звука DBD: Windows его не отдаёт. Ничего другого вместо него Fog Scout не записывает.',
    'Nur der Ton von Dead by Daylight.':
        'Только звук Dead by Daylight.',
    'Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“.':
        'Только звук Dead by Daylight, без музыки, браузера и других программ. Заменяет «Звук ПК».',
    'Nur der Ton von DBD':
        'Только звук DBD',
    'Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus.':
        'Тогда Windows записывает только звук Dead by Daylight. Музыки, браузера и других программ в записи нет, «Звук ПК» при этом выключается.',
    'Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert.':
        'Для этого Fog Scout сообщает Windows номер процесса, которому принадлежит окно DBD. Он используется только для звука, только во время записи или пока сохраняются последние секунды, и нигде не хранится. Игра при этом не открывается, не считывается и не изменяется.',
    'Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt.':
        'Разработчик Dead by Daylight этого не проверял и прямо не разрешал.',
    'Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.':
        'Сейчас идёт запись: с этого момента в ней не будет звука игры. Лучше переключить после матча.',
    'Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'Всё, что воспроизводит ваш ПК, кроме приложения Discord. В том числе музыка, браузер и другие голосовые программы.',
    'Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton.':
        'Голосовой чат Discord. Выкл. = в клипе нет звука Discord.',
    'Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.':
        'Ваш микрофон. Выкл. = в клипе нет звука микрофона.',
    'Still in dieser Aufnahme: {names}.':
        'Тишина в этой записи: {names}.',
    'Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.':
        'Здесь неизвестно, что на какой звуковой дорожке. Слышна первая.',
    'keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln, zum Beispiel weil sie den PC-Ton statt „DBD“ hat. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        'ни одного из выбранных источников звука нет в этой записи отдельно, например потому что в ней звук ПК вместо «DBD». Без галочки «Загружать только слышимый звук» она загружается со всеми звуковыми дорожками',
    'Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'Мгновенный клип без звука: ни одного из выбранных для него источников нет в этой записи отдельно.',
    'Diese Aufnahme lässt sich nicht pausieren.':
        'Эту запись нельзя приостановить.',
    'mit dieser Aufnahme gibt es keine Sofort-Clips':
        'с этой записью мгновенных клипов нет',
    'Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.':
        'У Discord здесь нет своей звуковой дорожки: его можно только включить или выключить.',
    'Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.':
        'У игры здесь нет своей звуковой дорожки: пока она включена, её громкость действует на весь звук.',
    'Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.':
        'Звук здесь не воспроизводится. Изображение идёт дальше, на экспорт это не влияет.',
    'Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …':
        'Видеокарта прервала работу — {file} кодируется процессором…',
    'Kodiere {file} mit dem Prozessor … {n} %':
        'Кодирование {file} процессором … {n} %',
    'Export mit der Grafikkarte abgebrochen: {why}':
        'Экспорт на видеокарте прерван: {why}',
    'Der Prozessor hat übernommen.':
        'Экспорт выполнил процессор.',
    'Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'Запись чёрная ({n}-й раунд подряд): {file}. Выберите в DBD в разделе «Графика» режим «Оконный полноэкранный».',
    'Aufnahme liegt ausserhalb des Aufnahmeordners: {path}':
        'Запись лежит вне папки записей: {path}',
    'Aufnahme nicht möglich':
        'Запись невозможна',
    'Aufnahme nicht möglich: {why}':
        'Запись невозможна: {why}',
    'Das Aufnahme-Laufwerk ist fast voll.':
        'Диск для записей почти заполнен.',
    'Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein.':
        'Окно DBD шире 4096 пикселей, такую ширину видеокарта не записывает. Установите в DBD меньшее разрешение.',
    'Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei.':
        'В записи нет микрофона: Windows его не находит или не даёт к нему доступ.',
    'Der Aufnahmeordner ist nicht erreichbar.':
        'Папка для записей недоступна.',
    'Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her.':
        'В записи нет звука ПК: Windows его не отдаёт.',
    'Die Aufnahme hat nicht reagiert.':
        'Запись не ответила.',
    'Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.':
        'Запись прервалась. Подробности в журнале.',
    'Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner.':
        'Не удалось объединить запись в один файл. Её части остаются в папке для записей.',
    'Die letzten Sekunden liessen sich nicht speichern.':
        'Не удалось сохранить последние секунды.',
    'Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen.':
        'В записи нет Discord: он не открыт. Он будет записываться, как только запустится.',
    'Fog Scout versucht es später noch einmal.':
        'Fog Scout попробует ещё раз позже.',
    'Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation).':
        'В Windows нет компонента, который нужен для записи (Media Foundation).',
    'Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon.':
        'Открыты две программы Discord. Пока вы не закроете одну из них, в записи не будет звука ПК.',
    'Aufnahme sieht beschädigt aus ({why}): {file}':
        'Запись выглядит повреждённой ({why}): {file}',
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein oder starte DBD neu.':
        'На записи только неподвижная картинка ({n}-й раунд подряд): {file}. Выберите в DBD в разделе «Графика» режим «Оконный полноэкранный» или перезапустите DBD.',
    'Aufnahmen mit Fog Scout':
        'Запись с Fog Scout',
    'Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles.':
        'Запись остановилась – остаток этого матча или весь матч отсутствует.',
    'Die Aufnahme war schon zu Ende':
        'Запись уже закончилась',
    'Die Grafikkarte kann dieses Bild nicht aufnehmen.':
        'Видеокарта не может записать это изображение.',
    'Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.':
        'Последние секунды не сохраняются: до следующего запуска DBD нет мгновенных клипов (F8) и предзаписи.',
    'Die letzten {n} s':
        'Последние {n} с',
    'Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten.':
        'Fog Scout работает от имени администратора и так не записывает. Запустите его обычным образом.',
    'Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'Fog Scout записывает каждый раунд: старт при баннере карты, стоп в конце раунда. Выкл.: никаких новых записей и клипов F8 — идущая запись заканчивается с раундом как обычно. Всё остальное в «Настройки → Записи».',
    'Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'Fog Scout сам записывает каждый раунд и называет его по карте и роли. F8 сохраняет клип, редактор его обрезает.',
    'Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'Нет изображения DBD. Выберите в DBD в разделе «Графика» режим «Оконный полноэкранный».',
    'Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Перезапуск сейчас невозможен: идёт раунд или запись либо сохраняется клип. Попробуйте позже.',
    'Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        'Записей пока нет — запись начнётся со следующего баннера карты. Раунды появляются здесь, клипы (F8 или из редактора) — на вкладке «Клипы».',
    'Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Обновление заблокировано: идёт запись – перезапуск прервал бы её. Остановите запись и снова нажмите «Обновить и перезапустить».',
    'Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner geschrieben.':
        'Во время записи ничего не добавляется — она как раз пишется в папку записей.',
    'die Aufnahme endete vor dem Rundenende':
        'запись закончилась раньше матча',
    'die Aufnahme ist nicht angelaufen':
        'запись не началась',
    'die Aufnahme liess sich nicht vorbereiten':
        'не удалось подготовить запись',
    'die letzten Sekunden laufen gerade nicht mit':
        'последние секунды сейчас не сохраняются',
    'die letzten Sekunden liessen sich nicht speichern':
        'не удалось сохранить последние секунды',
    'die letzten {n} s für F8 laufen mit':
        'последние {n} с хранятся для F8',
    'nicht benutzt':
        'не используется',
    'nicht bereit':
        'не готово',
    'Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        'Записей нет — раунды и клипы появляются здесь, «Импорт» добавляет другой видеофайл.',
    # ---- FSC-0112: the picture source in OBS
    'Bildquelle neu eingepasst: {name} ({old} → {new})': 'Источник изображения подогнан заново: {name} ({old} → {new})',
    'Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → Transformieren → An Bildschirm anpassen“ (Strg+F).':
        'Картинка не заполняет всю запись. В OBS выберите источник «{name}», затем «Правка → Преобразовать → Подогнать по размеру экрана» (Ctrl+F).',
    # ---- FSC-0110: the pages of the big editor
    'Ab hier':
        'Отсюда',
    'Bis hier':
        'До сюда',
    'Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie.':
        'Цвет числом, например #ff8800 — Enter применяет его.',
    'Diesen Kasten entfernen (Strg+Z holt ihn zurück).':
        'Удалить эту область (Ctrl+Z вернёт её).',
    'Dieser Ton-Clip':
        'Этот звуковой клип',
    'Eigene Musik (Spur A2)':
        'Своя музыка (дорожка A2)',
    'Farbton':
        'Оттенок',
    'Freie Farbe':
        'Свой цвет',
    'Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt.':
        'Свой цвет — щелчок открывает выбор ниже, последний запоминается.',
    'Ganze Aufnahme':
        'Вся запись',
    'Gefundener Text':
        'Найденный текст',
    'Gespeichert':
        'Сохранено',
    'Hinzufügen':
        'Добавить',
    'Kasten {n}':
        'Область {n}',
    'Kästen in diesem Clip':
        'Области в этом клипе',
    'OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'OBS ничего там не записал. Проверьте в OBS: источник в сцене записи, не заглушён, дорожка отмечена.',
    'Retusche':
        'Ретушь',
    'Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur und Export-Einstellungen dieser Aufnahme.':
        'Сохранить = проект для дальнейшей работы (Ctrl+S): монтаж, кадрирование, рисунки, цензура и настройки экспорта этой записи.',
    'Exportieren = das fertige Video.':
        'Экспорт = готовое видео.',
    'Sättigung und Helligkeit':
        'Насыщенность и яркость',
    'Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin.':
        'Цензура выключена: в готовом клипе областей не будет.',
    'Zuschauen':
        'Наблюдение',
    'in OBS aus':
        'выкл. в OBS',
    'keine Quelle':
        'нет источника',
    'nichts aufgenommen':
        'ничего не записано',
    "Noch nichts geändert – das Projekt entsteht mit der ersten Änderung.":
        "Пока ничего не изменено — проект появится с первым изменением.",
    "Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.": "Загрузка на YouTube: сначала подключите YouTube в настройках, раздел «Подключения».",
    "Clip teilen": "Поделиться",
    "Das Video ist auf YouTube, sein Link kommt gleich.": "Видео уже на YouTube, ссылка скоро появится.",
    "Editor": "Редактор",
    "Lautstärke: {n} %": "Громкость: {n} %",
    "Mehr: Aufnahmen nachtragen …": "Ещё: добавить недостающие записи …",
    "Nur Spielbild": "Только игра",
    "Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige.": "Только игра: без чёрных полей записи. Действует только на показ.",
    "Qualität und OBS-Werte": "Качество и параметры OBS",
    "Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.": "Уже на YouTube. Ссылка и повторная загрузка — в меню «…».",
    "Ton aus / an": "Звук выкл. / вкл.",
    "Wartet schon auf das Hochladen zu YouTube.": "Уже ожидает загрузки на YouTube.",
    "{n} Aufnahmen markiert": "Отмечено записей: {n}",
    "{n} Clips markiert": "Отмечено клипов: {n}",
    "Alle zurücksetzen": "Сбросить все",
    "Anzeige im Spiel": "Показ в игре",
    "Automatik und Farben": "Автоматика и цвета",
    "Bei einem Down stoppen": "Останавливать при падении",
    "Chase starten": "Начать погоню",
    "Chase stoppen": "Остановить погоню",
    "Die längere Chase bekommt den Punkt.": "Очко получает более долгая погоня.",
    "Dort lässt es sich auch mit der Maus verschieben.": "Там его можно передвинуть и мышью.",
    "Dunkle Fläche": "Тёмная подложка",
    "Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki.": "Второе нажатие запускает заново. Время высшего уровня по данным Dead by Daylight Wiki.",
    "Hook-Stufen zeigen": "Показывать стадии крюка",
    "Im Overlay …": "В оверлее …",
    "Im Spiel": "В игре",
    "Noch keine Runde – sie steht hier, sobald beide Seiten dran waren.": "Раундов пока нет – раунд появится здесь, когда сыграют обе стороны.",
    "Punkt geholt": "Очко получено",
    "Punkt: {name}": "Очко: {name}",
    "Runde {n}": "Раунд {n}",
    "Seite wechseln": "Сменить сторону",
    "Taste für „{action}“": "Клавиша для «{action}»",
    "Ton am Ende": "Звук в конце",
    "Unentschieden": "Ничья",
    "Unhook automatisch starten": "Запускать снятие автоматически",
    "höchstens 10 s darunter": "не более чем на 10 с меньше",
    "ist als Nächstes dran": "следующий",
    "länger als der Gegner": "дольше соперника",
    "s": "с",
    "weiter darunter": "меньше более чем на 10 с",
    # FSC-0095: the guide for the match data
    "Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog Scout das übernehmen.":
        "Теперь достаточно открывать страницу статистики после игры. В разделе «Настройки → Данные матчей» это можно поручить Fog Scout.",
    "Adresse kopieren":
        "Копировать адрес",
    "Adresse kopiert.":
        "Адрес скопирован.",
    "Anderer":
        "Другой",
    "Anleitung öffnen":
        "Открыть инструкцию",
    "Auf Tampermonkey klicken und „Berechtigungen“ öffnen.":
        "Нажмите на Tampermonkey и откройте «Разрешения».",
    "Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.":
        "На странице выберите свой браузер и добавьте расширение.",
    "Auf der Stats-Seite anmelden":
        "Войти на странице статистики",
    "Bei Tampermonkey auf „Details“ klicken.":
        "У Tampermonkey нажмите «Подробнее».",
    "Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?":
        "Вы вошли на странице статистики, и на ней видны матчи?",
    "Das Einrichten dauert ein paar Minuten und ist nur einmal nötig.":
        "Настройка занимает несколько минут и нужна только один раз.",
    "Das Skript liess sich nicht kopieren. Mehr dazu steht im Log.":
        "Не удалось скопировать скрипт. Подробности в журнале.",
    "Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert keine Namen anderer Spieler.":
        "Скрипт читает только то, что страница статистики загружает сама. Он ничего не запрашивает дополнительно и не сохраняет имена других игроков.",
    "Dein Login bleibt im Browser, Fog Scout sieht ihn nie.":
        "Ваш вход остаётся в браузере, Fog Scout его никогда не видит.",
    "Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.":
        "Ваш скрипт устарел. Нажмите «Установить скрипт» и подтвердите в Tampermonkey.",
    "Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus („Developer mode“).":
        "Включите переключатель пользовательских скриптов («Allow User Scripts») или режим разработчика («Developer mode»).",
    "Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen Match-Dateien und löscht sie danach.":
        "Папка, куда браузер сохраняет загрузки. Fog Scout читает там только свои файлы матчей и затем удаляет их.",
    "Die Adresse kopieren und oben im Browser einfügen: {address}":
        "Скопируйте адрес и вставьте его в адресную строку браузера: {address}",
    "Die Anleitung zeigt die Schritte für diesen Browser.":
        "Инструкция покажет шаги для этого браузера.",
    "Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.":
        "Не удалось удалить файл. Вы можете удалить его сами.",
    "Die Seite der Erweiterungen öffnen und Tampermonkey suchen.":
        "Откройте страницу расширений и найдите Tampermonkey.",
    "Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.":
        "Не удалось открыть страницу. Скопируйте адрес в свой браузер.",
    "Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.":
        "Связь работает. Но на странице статистики пока нет матчей.",
    "Diesen Ordner gibt es gerade nicht: {folder}":
        "Этой папки сейчас нет: {folder}",
    "Dieser Ordner lässt sich nicht lesen: {folder}":
        "Не удаётся прочитать эту папку: {folder}",
    "Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt weiter.":
        "Оставьте Fog Scout открытым рядом с браузером. Если закрыть инструкцию, позже вы продолжите с того же шага.",
    "Schliesst die Anleitung. Sie merkt sich, wo du bist.":
        "Закрывает инструкцию. Она помнит, где вы остановились.",
    "Ereignisse":
        "События",
    "Notiz":
        "Заметка",
    "Datum":
        "Дата",
    "Punkte":
        "Очки",
    "Angaben zur Runde":
        "Сведения о раунде",
    "Ein Klick springt kurz davor ins Video.":
        "Щелчок переходит в видео чуть раньше этого момента.",
    "Einen Schritt zurück.":
        "На шаг назад.",
    "Es kommt nichts an?":
        "Ничего не приходит?",
    "Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.":
        "Матчей уже сохранено: {n}. Вы всё равно можете пройти шаги.",
    "Genaue Kills, Escapes und Bloodpoints":
        "Точные убийства, побеги и очки крови",
    "Geschafft":
        "Готово",
    "Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf Englisch „Developer mode“.":
        "Если такого переключателя нет: на странице расширений включите режим разработчика, по-английски «Developer mode».",
    "Hilfe von Tampermonkey":
        "Справка Tampermonkey",
    "In welchen Ordner speichert dein Browser?":
        "В какую папку сохраняет ваш браузер?",
    "Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?":
        "Есть ли скрипт в Tampermonkey, включён ли он и вставлен ли целиком?",
    "Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden.":
        "Включён ли переключатель из шага 3? Затем обновите страницу статистики.",
    "Je nach Version des Browsers heissen die Schalter etwas anders.":
        "В разных версиях браузера переключатели называются немного по-разному.",
    "Kopiert das Skript in die Zwischenablage.":
        "Копирует скрипт в буфер обмена.",
    "Kopiert die Adresse in die Zwischenablage.":
        "Копирует адрес в буфер обмена.",
    "Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.":
        "Скопировано. В Tampermonkey выберите «Создать новый скрипт», замените всё (Ctrl+A, Ctrl+V) и сохраните с помощью Ctrl+S.",
    "Match-Daten einrichten":
        "Настроить данные матчей",
    "Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg.":
        "Ничего из этого нет? Справка Tampermonkey покажет путь.",
    "Nimm das Konto, mit dem du spielst.":
        "Используйте аккаунт, с которым играете.",
    "Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu.":
        "Выберите тот, в котором вы входите на страницу статистики. Следующие шаги будут для него.",
    "Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen.":
        "Разрешите пользовательские скрипты. Если Firefox спросит об этом при добавлении: согласитесь.",
    "Ohne diesen Schalter passiert nichts.":
        "Без этого переключателя ничего не произойдёт.",
    "Ordner wählen …":
        "Выбрать папку …",
    "Schalter im Browser umlegen":
        "Включить переключатель в браузере",
    "Schalter zeigen":
        "Показать переключатель",
    "Schaut wieder in den Download-Ordner von Windows.":
        "Снова смотрит в папку загрузок Windows.",
    "Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt alle noch einmal.":
        "Уже настраивали раньше? Тогда скрипт сохраняет только новые матчи. «Сохранить все матчи заново» получит их все ещё раз.",
    "Seite konnte nicht geöffnet werden: {error}":
        "Не удалось открыть страницу: {error}",
    "Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie.":
        "Серии Fog Scout считает и без этих данных. Точные цифры есть на странице статистики Dead by Daylight. Браузер сохраняет их в файл, а Fog Scout его читает.",
    "Skript installieren":
        "Установить скрипт",
    "Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.":
        "Как только файл появится, всё продолжится само. Fog Scout проверяет каждые несколько секунд.",
    "Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}":
        "Браузер сохраняет в другое место? Fog Scout смотрит в эту папку: {folder}",
    "Tampermonkey hinzufügen":
        "Добавить Tampermonkey",
    "Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine Matches speichert.":
        "Tampermonkey — это расширение для браузера. Оно запускает небольшой скрипт, который сохраняет ваши матчи.",
    "Tampermonkey öffnen":
        "Открыть Tampermonkey",
    "Warten auf deine Matches":
        "Ожидание ваших матчей",
    "Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.":
        "Подождите, пока появятся ваши матчи. Затем скрипт сохранит их сам.",
    "Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.":
        "Продолжите после игры: пока запущен Dead by Daylight, Fog Scout не открывает страниц.",
    "Welchen Browser benutzt du?":
        "Какой браузер вы используете?",
    "Wieder der Download-Ordner":
        "Снова папка загрузок",
    "Zum nächsten Schritt.":
        "К следующему шагу.",
    "Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.":
        "Сначала выберите браузер. Затем здесь появится, что делать дальше.",
    "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.":
        "Открывает инструкцию: шаг за шагом к убийствам, побегам и очкам крови в статистике.",
    "Zurück zu Schritt 3.":
        "Назад к шагу 3.",
    "{name} ist da, lässt sich aber noch nicht lesen.":
        "{name} уже есть, но пока не читается.",
    "{n} Matches gelesen, davon {new} neu.":
        "Прочитано матчей: {n}, из них новых: {new}.",
    "{n} Matches gelesen. Alle waren schon bekannt.":
        "Прочитано матчей: {n}. Все они уже были известны.",
    "Öffnet die Hilfe auf tampermonkey.net in deinem Browser.":
        "Открывает справку на tampermonkey.net в вашем браузере.",
    "Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.":
        "Открывает страницу статистики. Скрипт ещё раз сохранит последние 30 матчей.",
    "Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.":
        "Если открылся не ваш браузер, скопируйте адрес в свой.",
    "Öffnet stats.deadbydaylight.com in deinem Browser.":
        "Открывает stats.deadbydaylight.com в вашем браузере.",
    "Öffnet tampermonkey.net in deinem Browser.":
        "Открывает tampermonkey.net в вашем браузере.",
    "„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“.":
        "Включите переключатель пользовательских скриптов, по-английски «Allow User Scripts».",
    "„Stats-Seite öffnen“ klicken und dich dort anmelden.":
        "Нажмите «Открыть страницу статистики» и войдите там.",
    "„Tampermonkey öffnen“ klicken.":
        "Нажмите «Открыть Tampermonkey».",
    "„Skript installieren“ klicken.":
        "Нажмите «Установить скрипт».",
    "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.":
        "Проводит по настройке данных матчей шаг за шагом. Запоминает, где вы остановились.",
    'Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.':
        'Улучшения: все у выбранного убийцы. Рассчитываются те, что дают Haste, Hindered, Mangled или скорость действий; сама сила учитывается только там, где её усиливает выбранное улучшение.',
    # FSC-0115: the calculator's page
    "Reparieren":
        "Починка",
    "Heilen":
        "Лечение",
    "Bewegung":
        "Передвижение",
    "Vaults":
        "Перелезание",
    "Totems, Tore":
        "Тотемы, ворота",
    "Am Haken":
        "На крюке",
    "Angriffe":
        "Атаки",
    "Ein Generator, alle zusammen":
        "Один генератор, все вместе",
    "wirkt hier nicht":
        "здесь не действует",
    "nicht berechnet":
        "не рассчитано",
    "kein Einfluss":
        "не влияет",
    "Keine Perks":
        "Без навыков",
    "Items und Add-ons":
        "Предметы и улучшения",
    "Kicks des Killers":
        "Удары убийцы",
    "Add-ons des Killers":
        "Улучшения убийцы",
    "Dein Ergebnis":
        "Ваш результат",
    "Was die grosse Zahl zeigt":
        "Что показывает большое число",
    "Gespeicherter Build":
        "Сохранённый билд",
    "Name des Builds":
        "Название билда",
    "Gespeichert: {name}":
        "Сохранено: {name}",
    "Build löschen":
        "Удалить билд",
    "„{name}“ aus den gespeicherten Builds löschen?":
        "Удалить «{name}» из сохранённых билдов?",
    "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – darum können sich die Zahlen unterscheiden.":
        "Полосы складываются по порядку. «Что влияет сильнее всего?» показывает, что изменилось бы без одного этого элемента, – поэтому числа могут отличаться.",
    "Was bringt am meisten?":
        "Что влияет сильнее всего?",
    "Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.":
        "Пока ничего не выбрано. Содержимое билдов появится здесь, по силе влияния.",
    "Meine Builds":
        "Мои билды",
    "Letztes Loadout übernehmen":
        "Взять последнее снаряжение",
    "So kommt die Zeit zustande":
        "Из чего складывается время",
    "So kommt das Tempo zustande":
        "Из чего складывается скорость",
    "Für alle":
        "Для всех",
    "Great Checks":
        "Отличные проверки",
    "Verfehlt":
        "Проваленные",
    "Kicks je Generator":
        "Удары на генератор",
    "Weg nach Kick":
        "Уход после удара",
    "Laufweg":
        "Путь",
    "Alle Ergebnisse":
        "Все результаты",
    "In die gewählte Karte laden":
        "Загрузить в выбранную карточку",
    "In dieser Karte ist noch nichts gewählt.":
        "В этой карточке пока ничего не выбрано.",
    "Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.":
        "Нельзя сохранить больше {n} билдов – сначала удалите один.",
    "Geladen: {name}":
        "Загружено: {name}",
    "Gelöscht: {name}":
        "Удалено: {name}",
    "fünf, alle zusammen":
        "пять, все вместе",
    "ein Generator, alle":
        "один генератор, все",
    "fünf, jeder allein":
        "пять, поодиночке",
    "Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.":
        "Без базового значения здесь нечего складывать.",
    "Perk für {who}, Platz {n}":
        "Навык: {who}, место {n}",
    "Add-on für {who}, Platz {n}":
        "Улучшение: {who}, место {n}",
    "Item für {who}":
        "Предмет: {who}",
    "Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.":
        "Сначала выберите убийцу выше – здесь появятся его улучшения.",
    "Zuerst ein Item wählen – seine Add-ons stehen dann hier.":
        "Сначала выберите предмет – здесь появятся его улучшения.",
    "Für dieses Item gibt es keine Add-ons.":
        "Для этого предмета нет улучшений.",
    "Rechnet mit {n} % Great Skill Checks.":
        "Расчёт при {n} % отличных проверок реакции.",
    "der Killer kostet":
        "убийца отнимает",
    "Killer wählen":
        "Выбрать убийцу",
    "Spart {t} bei „{what}“.":
        "Экономит {t}: «{what}».",
    "Kostet {t} bei „{what}“.":
        "Отнимает {t}: «{what}».",
    "Ändert „{what}“ um {t}.":
        "Меняет «{what}» на {t}.",
    "Zählt hier mit, ändert mit diesen Builds aber nichts.":
        "Здесь учитывается, но с этими билдами ничего не меняет.",
    "Tokens: {names}":
        "Жетоны: {names}",
    "Build speichern":
        "Сохранить билд",
    "Vergleich merken":
        "Запомнить для сравнения",
    "Perks":
        "Навыки",
    "Items":
        "Предметы",
    "Auf ein Feld klicken: hier steht, was es bringt.":
        "Нажмите на плитку: здесь будет показано, что она даёт.",
    "Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich.":
        "Влияет не на этот результат, а на другую область.",
    "Ohne berechenbare Wirkung.":
        "Без рассчитываемого эффекта.",
    "sortiert nach Wirkung auf dein Ergebnis":
        "по влиянию на ваш результат",
    "An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird.":
        "Вкл.: только то, что меняет результат. Выкл.: всё, включая то, что здесь не действует или не рассчитывается.",
    "Auswahl":
        "Выбор",
    "leer":
        "пусто",
    "Nichts gefunden.":
        "Ничего не найдено.",
    "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen nur auf diesem PC.":
        "Показывает или скрывает сохранённые билды: загрузить, удалить, дать имя следующему. Они хранятся только на этом ПК.",
    "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten Match-Daten in den Rechner.":
        "Переносит в калькулятор навыки, предмет или убийцу и улучшения из самого нового матча в импортированных данных.",
    "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem Inhalt. Derselbe Name ersetzt den alten Stand.":
        "Сохраняет билд выбранной карточки под именем из «Мои билды»; без имени – по содержимому. То же имя заменяет прежний вариант.",
    "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte des Killers.":
        "Помещает сохранённый билд в выбранную карточку. Билд убийцы всегда идёт в карточку убийцы.",
    "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.":
        "Удаляет сохранённый билд из списка. Содержимое карточек остаётся.",
    "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.":
        "Запоминает текущий выбор (билды и допущения) как билд A. Затем он стоит вверху и в таблице рядом со всем, что вы меняете, – так можно сравнить два билда.",
    "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu bleibt gemerkt.":
        "Показывает по шагам, как билды и убийца меняют результат. Открыто или закрыто – запоминается.",
    "Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf das Feld.":
        "Ставит показанное в выбранное место. То же делает двойной щелчок по плитке.",
    "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. Ein Item ersetzt das bisherige.":
        "Ставит показанное каждому выжившему команды, у кого его ещё нет и есть свободное место. Предмет заменяет прежний.",
    "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.":
        "Освобождает выбранное место. То же делает щелчок правой кнопкой по месту или Del.",
    "Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.":
        "Применяет билд выбранной карточки – навыки, предмет, улучшения – ко всем выжившим команды.",
    # FSC-0100: OBS einrichten
    "Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und Passwort hier eintragen.":
        "Вручную: в OBS откройте Сервис → Настройки сервера WebSocket и включите сервер, затем введите порт и пароль здесь.",
    "Bitte OBS schliessen. Danach geht es von selbst weiter.":
        "Закройте OBS. Дальше всё пойдёт само.",
    "Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst.":
        "Теперь откройте OBS. Fog Scout подключится сам.",
    "OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen.":
        "OBS не отвечает. Закройте OBS и откройте снова.",
    "OBS ist verbunden. Port und Passwort sind übernommen.":
        "OBS подключён. Порт и пароль перенесены.",
    "Fog Scout läuft als Administrator und ändert dann nichts an OBS.":
        "Fog Scout запущен от имени администратора и в этом случае ничего не меняет в OBS.",
    "OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com.":
        "OBS не найден. Его можно бесплатно скачать на obsproject.com.",
    "Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann.":
        "У вас портативная версия OBS, Fog Scout не может её настроить.",
    "Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit steuern, darum schaltet Fog Scout ihn nicht ein.":
        "Сервер WebSocket в OBS настроен без пароля. Другие устройства в вашей сети могли бы управлять OBS, поэтому Fog Scout его не включает.",
    "Fog Scout kann die Einstellungen von OBS nicht sicher ändern.":
        "Fog Scout не может безопасно изменить настройки OBS.",
    "Zu lange auf OBS gewartet. Versuche es noch einmal.":
        "Слишком долгое ожидание OBS. Попробуйте ещё раз.",
    "Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen.":
        "Порт или пароль за это время изменили вручную, поэтому ничего не перенесено.",
    "Der WebSocket-Server in OBS ist schon eingeschaltet.":
        "Сервер WebSocket в OBS уже включён.",
    # the page "Einstellungen" (FSC-0118)
    "Zeigt oder verbirgt die Karte.": "Показывает или скрывает карту.",
    "Nächste Fassung derselben Map.": "Следующий вариант той же карты.",
    "Karte im Spiel mit der Maus ziehen.": "Перетаскивание карты мышью в игре.",
    "Dreht um 90 Grad.": "Поворот на 90 градусов.",
    "Bei Maps mit mehreren Etagen.": "Для карт с несколькими этажами.",
    "Sucht den Map-Namen sofort.": "Сразу ищет название карты.",
    "Nimmt die Karte weg und sucht neu.": "Убирает карту и ищет снова.",
    "Zählt für deine Serie.": "Идёт в вашу серию.",
    "Beendet deine Serie.": "Прерывает вашу серию.",
    "Speichert zugleich den Sofort-Clip.": "Заодно сохраняет мгновенный клип.",
    "Auch ausserhalb einer Runde.": "И вне раунда.",
    "Stoppt alle vier.": "Останавливает все четыре.",
    "Du wechselst zwischen Killer und Survivor.": "Смена между убийцей и выжившим.",
    "So sieht Fog Scout aus.": "Как выглядит Fog Scout.",
    "Was beim Anmelden und Minimieren geschieht.": "Что происходит при входе и сворачивании.",
    "Sicherung": "Резервная копия",
    "Damit nichts verloren geht.": "Чтобы ничего не пропало.",
    "Fog Scout fragt vorher nach.": "Fog Scout сначала спросит.",
    "Im Match": "В матче",
    "Was Fog Scout vom Bildschirm liest.": "Что Fog Scout читает с экрана.",
    "Sprache im Spiel": "Язык в игре",
    "Map-Namen": "Названия карт",
    "Selten nötig.": "Нужно редко.",
    "Nach der Runde": "После раунда",
    "Beginn und Ende": "Начало и конец",
    "Bild und Ton": "Изображение и звук",
    "Was im Video zu sehen und zu hören ist.": "Что видно и слышно в видео.",
    "Mehr mit OBS": "Ещё с OBS",
    "Von stats.deadbydaylight.com.": "С stats.deadbydaylight.com.",
    "Runden, die nicht als normale zählen.": "Раунды, которые не считаются обычными.",
    "Dienste": "Сервисы",
    "Jeder ist freiwillig. Fog Scout läuft auch ohne.": "Все по желанию. Fog Scout работает и без них.",
    "Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken.":
        "Работают и в игре. Чтобы изменить, щёлкните клавиши и нажмите новые.",
    "Pop-up": "Окно",
    "Ganze Platte": "Весь диск",
    "Sprache / Language": "Язык / Language",
    "Für Fog Scout. Die Sprache im Spiel steht unter Erkennung.":
        "Для Fog Scout. Язык игры — в разделе «Распознавание».",
    "Hell, dunkel oder fast schwarz für OLED-Bildschirme.": "Светлое, тёмное или почти чёрное для OLED-экранов.",
    "Für Schalter, Knöpfe und Markierungen.": "Для переключателей, кнопок и выделения.",
    "Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe.":
        "Тёмно-зелёный фон, светлый текст, янтарный акцент.",
    "Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel.":
        "Для всех страниц Fog Scout, но не для оверлея в игре.",
    "Anordnung": "Расположение",
    "Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge.":
        "Страницы, вкладки и блоки снова в исходном порядке.",
    "Startet nach der Anmeldung und wartet unten rechts bei der Uhr.":
        "Запускается после входа и ждёт справа внизу у часов.",
    "Beim Minimieren zur Uhr": "Сворачивать к часам",
    "Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es zurück.":
        "Окно исчезает с панели задач. Двойной щелчок по значку вернёт его.",
    "Führt noch einmal Schritt für Schritt durch das Wichtigste.": "Ещё раз проведёт по самому важному шаг за шагом.",
    "Version": "Версия",
    "Fragt GitHub, nur bei diesem Klick.": "Спрашивает GitHub только по этому щелчку.",
    "Neue Version": "Новая версия",
    "Installiert wird nie, solange DBD läuft.": "Никогда не устанавливает, пока запущен DBD.",
    "Updates beim Start holen": "Получать обновления при запуске",
    "Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben.":
        "Только через ярлык. Ваши изменения никогда не перезаписываются.",
    "Tägliche Kopie": "Ежедневная копия",
    "Runden und Match-Daten, jeweils die letzten 14 Stände.": "Раунды и данные матчей, последние 14 копий.",
    "Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen.":
        "Раунды, данные матчей, настройки и свои карты в одном файле. Без записей.",
    "In eine Datei speichern oder aus einer Datei laden.": "Сохранить в файл или загрузить из файла.",
    "Ordner": "Папки",
    "Deine Daten und die mitgelieferten Karten im Explorer.": "Ваши данные и карты из комплекта в Проводнике.",
    "Fragt vorher nach und legt eine Kopie an.": "Сначала спросит и сделает копию.",
    "Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog Scout neu.":
        "Раунды, данные матчей, свои картинки и заметки останутся. Затем Fog Scout перезапустится.",
    "Map automatisch erkennen": "Распознавать карту автоматически",
    "Die passende Karte erscheint, sobald der Map-Name im Spiel steht.":
        "Нужная карта появится, как только в игре покажется её название.",
    "Nach der Runde ausblenden": "Скрывать после раунда",
    "Auch in der Lobby, beim Laden und wenn DBD zu ist.": "Также в лобби, при загрузке и когда DBD закрыт.",
    "In Menüs ausblenden": "Скрывать в меню",
    "Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc.":
        "Пока в игре виден указатель мыши, например по Esc.",
    "Punkte mitzählen": "Считать очки",
    "Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde.":
        "Считает очки справа вверху и сохраняет их по категориям вместе с раундом.",
    "Ergebnis mitschreiben": "Записывать результат",
    "Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind.":
        "Запоминает в конце, кто сбежал, пока нет официальных данных.",
    "Sprachen im Spiel": "Языки в игре",
    "In welchen Sprachen Fog Scout Map-Namen sucht.": "На каких языках Fog Scout ищет названия карт.",
    "Sprache selbst erkennen": "Определять язык самостоятельно",
    "Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu.":
        "Если в игре другой язык, он добавится сам.",
    "Auch erkennen, wenn etwas über DBD liegt": "Распознавать, даже если DBD перекрыт",
    "Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist.":
        "Например, окном браузера. Только пока DBD в фоне.",
    "Wie oft nachsehen": "Как часто смотреть",
    "Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung.":
        "Чаще — карта найдётся чуть раньше, но нагрузка выше.",
    "Verdecktes Fenster, wie oft nachgesehen wird": "Перекрытое окно: как часто смотреть",
    "Mit Ton, damit du in der Wartezeit etwas anderes tun kannst.":
        "Со звуком, чтобы во время ожидания можно было заняться другим.",
    "READY nicht vergessen": "Не забыть «ГОТОВ»",
    "Wenn der Countdown abläuft und du noch nicht bereit bist.": "Когда отсчёт заканчивается, а вы ещё не готовы.",
    "Runde ohne Blutpunkte": "Раунд без очков крови",
    "Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht.":
        "После раунда их столько же, видимо, достигнут предел.",
    "Eine Minute nach Beginn stand noch kein Map-Name im Bild.":
        "Через минуту после начала названия карты всё ещё не было.",
    "Bilanz der Sitzung": "Итоги сессии",
    "Runden, Spielzeit und Kills, sobald du DBD beendest.": "Раунды, время игры и убийства, как только закроете DBD.",
    "Match-Daten holen": "Получить данные матчей",
    "Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind.":
        "Когда много раундов ещё не сверено со страницей статистики.",
    "Match-Daten eingelesen": "Данные матчей загружены",
    "Wie viele Matches dazukamen und dass die Datei gelöscht ist.": "Сколько матчей добавилось и что файл удалён.",
    "Nur wenn DBD im Hintergrund ist": "Только когда DBD в фоне",
    "Solange du im Spiel bist, bleibt es still.": "Пока вы в игре, будет тихо.",
    "Meldung ausprobieren": "Проверить уведомление",
    "Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows.":
        "В игре — своё окно справа внизу, иначе уведомление Windows.",
    "Aufnehmen mit": "Записывать с помощью",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm.":
        "OBS даёт больше выбора, Fog Scout не требует второй программы.",
    "Startet und stoppt von selbst.": "Начинается и останавливается сама.",
    "Ordner für Aufnahmen": "Папка для записей",
    "Ist er voll, gehen die ältesten Aufnahmen zuerst.": "Когда места нет, сначала удаляются старые записи.",
    "Schon beim Laden beginnen": "Начинать уже при загрузке",
    "Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm.":
        "Начало раунда точно попадёт в запись, вместе с экраном загрузки.",
    "Nach dem Ende weiter aufnehmen": "Продолжать после конца",
    "So ist das Ergebnis noch zu sehen.": "Чтобы был виден результат.",
    "Sekunden davor mitspeichern": "Сохранять секунды до начала",
    "Nimmt mit, was kurz vor der Aufnahme war.": "Добавляет то, что было прямо перед записью.",
    "Nur das DBD-Fenster": "Только окно DBD",
    "Ohne Discord, Benachrichtigungen und andere Fenster.": "Без Discord, уведомлений и других окон.",
    "Overlay ins Video": "Оверлей в видео",
    "Wähle, was davon im Video zu sehen ist.": "Выберите, что из него видно в видео.",
    "Stellt OBS ein, sobald DBD startet.": "Настраивает OBS, как только запустится DBD.",
    "Sofort-Clip mit F8": "Мгновенный клип по F8",
    "Speichert die letzten Sekunden als eigenes Video.": "Сохраняет последние секунды отдельным видео.",
    "Editor-Projekte von selbst speichern": "Сохранять проекты редактора автоматически",
    "Ausgeschaltet speichert nur Strg+S.": "Если выключено, сохраняет только Ctrl+S.",
    "Farming-Runden getrennt ablegen": "Хранить фарм-раунды отдельно",
    "Behaltene Aufnahmen und solche mit einer Marke bleiben.": "Оставленные записи и записи с меткой не удаляются.",
    "OBS mit DBD starten": "Запускать OBS вместе с DBD",
    "Falls es noch nicht läuft. OBS öffnet sich minimiert.": "Если он ещё не запущен. OBS откроется свёрнутым.",
    "Zwischenspeicher nur beim Spielen": "Буфер повтора только во время игры",
    "Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn.":
        "Запускает буфер повтора OBS вместе с DBD и затем останавливает. Нужен для F8.",
    "Szene mit dem Spiel wechseln": "Менять сцену вместе с игрой",
    "Zum Beispiel mit Kamera in der Lobby und ohne im Match.": "Например, с камерой в лобби и без неё в матче.",
    "Zugang zu OBS": "Доступ к OBS",
    "OBS mitstarten, Zwischenspeicher, Szenen wechseln": "Запуск OBS, буфер повтора, смена сцен",
    "Abgleich": "Сверка",
    "Stats-Seite nach dem Spielen öffnen": "Открывать страницу статистики после игры",
    "Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels.":
        "Получает последние 30 матчей, как только закроете DBD. Никогда во время игры.",
    "Im Browser einrichten": "Настроить в браузере",
    "Einmal nötig, damit die Seite deine Matches speichert.": "Нужно один раз, чтобы страница сохраняла ваши матчи.",
    "Ohne Crossplay ist Farming": "Без кроссплея — это фарм",
    "Runden, bei denen Crossplay in der Lobby aus war.": "Раунды, где в лобби был выключен кроссплей.",
    "Alle Runden auf diesem Server": "Все раунды на этом сервере",
    "Zählen ebenfalls als Farming.": "Тоже считаются фармом.",
    "Farming-Gegner": "Соперники для фарма",
    "Rechtsklick auf einen Charakter unter Statistik › Gegner.":
        "Щёлкните персонажа правой кнопкой в «Статистика › Соперники».",
    "Alle Matches neu holen": "Получить все матчи заново",
    "Die letzten 30, zum Beispiel nach einer Neuinstallation.": "Последние 30, например после переустановки.",
    "Für die Fehlersuche: nur Feldnamen, keine Werte.": "Для поиска ошибок: только имена полей, без значений.",
    "Neu holen, Aufbau speichern": "Получить заново, сохранить структуру",
    "Nimmt deine Runden auf.": "Записывает ваши раунды.",
    "Zeigt in der Musikkarte, was als Nächstes kommt.": "Показывает в карточке музыки, что будет дальше.",
    "Lädt deine Clips hoch, Runden nur auf Wunsch.": "Загружает клипы, раунды — только по желанию.",
    "Hilft in der Suche und in den Editoren, nur auf deinen Klick.":
        "Помогает в поиске и редакторах, только по вашему щелчку.",
    "Spielserver": "Игровые серверы",
    "Welche Regionen DBD für dich nehmen darf, mit Ping.": "Какие регионы DBD может выбирать, с пингом.",
    "Alle Tasten zurücksetzen": "Сбросить все клавиши",
    "Setzt alle auf die Belegung vom ersten Start.": "Возвращает клавиши первого запуска.",
    "Fragen und Ideen": "Вопросы и идеи",
    "Starten": "Начать",
    "Jetzt suchen": "Проверить",
    "Sichern …": "Сохранить…",
    "Wiederherstellen …": "Восстановить…",
    "Importieren …": "Импорт…",
    "Daten öffnen": "Открыть данные",
    "Karten öffnen": "Открыть карты",
    "Löschen …": "Удалить…",
    "Zurücksetzen …": "Сбросить…",
    "{n} pro Sekunde": "{n} в секунду",
    "Testen": "Проверить",
    "Ändern …": "Изменить…",
    "Skript kopieren": "Копировать скрипт",
    "Öffnen": "Открыть",
    "Meldungen": "Уведомления",
    "Mit der Runde zu einer Datei verbinden": "Объединять с раундом в один файл",
    "Sonst liegt der Anfang als eigene Datei daneben.": "Иначе начало лежит рядом отдельным файлом.",
    "Im Video zeigen": "Показывать в видео",
    "Aufnehmen": "Записывать",
    "Jede Quelle auf eigener Tonspur": "Каждый источник на своей дорожке",
    "So kannst du später im Clip-Editor zum Beispiel Discord ausschalten.":
        "Тогда в редакторе клипов можно, например, отключить Discord.",
    "Kurze Meldung zeigen": "Показывать короткое сообщение",
    "Unten rechts, auch im Spiel, ohne Ton.": "Справа внизу, и в игре тоже, без звука.",
    "Zugang": "Доступ",
    "„Als nächstes“ zeigen": "Показывать «Далее»",
    "Unter oder neben dem laufenden Lied.": "Под текущей песней или рядом с ней.",
    "Einmal einrichten": "Настроить один раз",
    "Clips von selbst hochladen": "Загружать клипы автоматически",
    "Wer sie sehen darf": "Кто может их видеть",
    "In Playlists einsortieren": "Раскладывать по плейлистам",
    "Danach einmal neu verbinden.": "После этого подключитесь заново.",
    "Dienst": "Сервис",
    "Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten.":
        "У каждого свой ключ, своя модель и своя стоимость.",
    "Fragen in der Suche": "Вопросы в поиске",
    "Fragen zur Statistik": "Вопросы о статистике",
    "Vorschläge im Clip-Editor": "Предложения в редакторе клипов",
    "Dabei Standbilder mitschicken": "Отправлять при этом стоп-кадры",
    "Vorschläge im Bild-Editor": "Предложения в редакторе изображений",
    "Was gesendet wird": "Что отправляется",
    "Kosten": "Стоимость",
    "Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Все участники разговора должны согласиться на запись.",
    "In Lobby und Menü": "В лобби и меню",
    "Dashboard öffnen": "Открыть панель",
    "Trennen": "Отключить",
    "Datei laden …": "Загрузить файл…",
    "Schlüssel (API-Key)": "Ключ (API key)",
    "Übriger PC-Ton": "Прочий звук ПК",
    "Alles zusammen": "Всё вместе",
    "Ein": "Вкл.",
    "heute": "сегодня",
    "nichts": "ничего",
    "gestern": "вчера",
    "{n} von {total} Meldungen sind ein.": "Включено уведомлений: {n} из {total}.",
    "Kostenlos und offen, ein Fan-Projekt.": "Бесплатно и открыто, фанатский проект.",
    "{used} belegt, {free} frei. Voll? Dann gehen die ältesten.":
        "Занято {used}, свободно {free}. Когда места нет, удаляются старые.",
    "zuletzt {day}": "последняя: {day}",
    "keine": "нет",
    "ein": "вкл.",
    "Maps werden von selbst erkannt.": "Карты распознаются автоматически.",
    "Maps werden nicht von selbst erkannt.": "Карты не распознаются автоматически.",
    "{n} fehlen": "{n} не сверено",
    "{n} offen": "{n} без результата",
    "Noch keine offiziellen Match-Daten.": "Официальных данных матчей пока нет.",
    "{n} von {total} Diensten verbunden, Spielserver: {words}.":
        "Подключено сервисов: {n} из {total}, игровые серверы: {words}.",
    "{n} von {total} Diensten verbunden.": "Подключено сервисов: {n} из {total}.",
    "{n} von {total} Hotkeys belegt, keiner doppelt.": "Назначено клавиш: {n} из {total}, повторов нет.",
    "{n} von {total} Hotkeys belegt, {double} doppelt.": "Назначено клавиш: {n} из {total}, повторов: {double}.",
    "Letzte Aufnahme": "Последняя запись",
    "alles abgeglichen": "всё сверено",
    "{n} Runden seit dem letzten Abgleich.": "Раундов после последней сверки: {n}.",
    "Alle Runden sind abgeglichen.": "Все раунды сверены.",
    "Ohne": "Нет",
    "Belegt": "Назначено",
    "Ohne Taste": "Без клавиши",
    "Doppelt": "Повторы",
    "Nur solange DBD vorne ist": "Только когда DBD впереди",
    "Mehr dazu": "Подробнее",
    "Zuklappen": "Свернуть",
    "{n} geändert": "Изменено: {n}",
    "In Einstellungen suchen": "Поиск в настройках",
    "Zeigt nur, was du anders eingestellt hast als beim ersten Start":
        "Показывает только то, что отличается от первого запуска",
    "Weitere zeigen": "Показать ещё",
    "Suche": "Поиск",
    "Geändert": "Изменено",
    "{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.":
        "Настроек: {n}. Щелчок слева снова откроет раздел.",
    "Wofür": "Для чего",
    "Zustand": "Состояние",
    "Auf Standard: {value}": "По умолчанию: {value}",
    "Deine Belegung": "Ваши клавиши",
    "Alles wie beim ersten Start.": "Всё как при первом запуске.",
    "Noch keine Aufnahme. Die nächste erscheint hier.": "Записей пока нет. Следующая появится здесь.",
    "Stand": "Сводка",
    "Anders als beim ersten Start": "Отличия от первого запуска",
    "Runde": "Раунд",
    # the page "Einstellungen" (FSC-0118)
    "Programmstart": "Запуск",
    "Runden werden nicht aufgenommen.": "Раунды не записываются.",
    "Jede Runde wird mit {name} aufgenommen, {size} frei.":
        "Каждый раунд записывается с помощью {name}, свободно {size}.",
    "Jede Runde wird mit {name} aufgenommen.": "Каждый раунд записывается с помощью {name}.",
    "Fog Scout {version}, letzte Sicherung {day}.": "Fog Scout {version}, последняя копия: {day}.",
    "Fog Scout {version}, noch keine Sicherung.": "Fog Scout {version}, копий пока нет.",
    # FSC-0097: one rule for every streak
    "Serie {n}":
        "Серия {n}",
    "{n} vom Bildschirm oder von Hand":
        "{n} с экрана или вручную",
    "keine Killer-Runden mit Ergebnis":
        "нет раундов за убийцу с результатом",
    "keine Survivor-Runden mit Ergebnis":
        "нет раундов за выжившего с результатом",
    "zählt nicht (von Hand)":
        "не считается (вручную)",
    "wahrscheinlich {result}":
        "вероятно, {result}",
    "{result} (laut Ergebnis)":
        "{result} (по экрану итогов)",
    # FSC-0097: the overview asks for an unclear result
    "1 Runde braucht dein Ergebnis":
        "1 раунд ждёт вашего результата",
    "{n} Runden brauchen dein Ergebnis":
        "Раунды без результата: {n}",
    "Alle ansehen":
        "Показать все",
    "Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden.":
        "Раунд не входит ни в одну серию. Изменить это можно в разделе «Статистика → Последние раунды».",
    "Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken.":
        "Результат не сохранён: файл сейчас занят. Нажмите ещё раз.",
    "Ergebnis unbekannt":
        "результат неизвестен",
    "Letzte Antwort zurückgenommen.":
        "Последний ответ отменён.",
    "Nein, gewonnen":
        "Нет, победа",
    "Nein, verloren":
        "Нет, поражение",
    "Nicht zählen":
        "Не считать",
    "Nimmt deine letzte Antwort zurück: {round}":
        "Отменяет ваш последний ответ: {round}",
    "Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden.":
        "Показывает все раунды без результата, выделенные в разделе «Статистика → Последние раунды».",
    "Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt.":
        "Засчитывает раунд в сериях как победу, пока его нет на странице статистики.",
    "Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt.":
        "Засчитывает раунд в сериях как поражение, пока его нет на странице статистики.",
    "als gewonnen gezählt":
        "засчитан как победа",
    "als verloren gezählt":
        "засчитан как поражение",
    "wird nicht gezählt":
        "не считается",
    "gewonnen":
        "победа",
    "verloren":
        "поражение",
    "noch {n} offen":
        "ещё без результата: {n}",
    # FSC-0100: der Knopf
    "OBS einrichten":
        "Настроить OBS",
    "obsproject.com öffnen":
        "Открыть obsproject.com",
    "Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. Nur auf deinen Klick.":
        "Включает сервер WebSocket в OBS и переносит порт и пароль. Только по вашему щелчку.",
    "Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal geschlossen sein.":
        "Fog Scout включает сервер WebSocket в OBS и переносит порт и пароль. Для этого OBS нужно один раз закрыть.",
    "Hört auf zu warten. Deine bisherigen Werte bleiben.":
        "Прекращает ожидание. Ваши прежние значения остаются.",
    "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.":
        "Открывает в браузере страницу загрузки OBS. Fog Scout ничего не скачивает и не устанавливает.",
    # FSC-0100: kurze Pause
    "Einen Moment …":
        "Один момент …",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken.":
        "В браузере откроется вкладка Tampermonkey. Нажмите там «Установить».",
    "Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 oder 3.":
        "Браузер показывает только текст? Значит, нет Tampermonkey или переключатель выключен. Вернитесь к шагу 2 или 3.",
    "Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.":
        "Не получается или открывается не ваш браузер? Тогда используйте «Копировать скрипт».",
    "Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.":
        "Затем удалите в Tampermonkey старый скрипт «DbD Map Scout – match export», иначе сохранять будут оба.",
    "Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.":
        "Не удалось открыть страницу. Используйте «Копировать скрипт».",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.":
        "Открывает скрипт в вашем браузере со страницы Fog Scout на GitHub.",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter Einstellungen → Match-Daten hilft weiter.":
        "В браузере откроется вкладка Tampermonkey. Нажмите там «Установить». Если браузер показывает только текст, нет Tampermonkey или выключен переключатель пользовательских скриптов. Поможет инструкция: Настройки → Данные матчей.",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet sich nichts.":
        "Открывает скрипт в вашем браузере со страницы Fog Scout на GitHub. Затем Tampermonkey спросит, установить ли его. Сам Fog Scout его никогда не загружает. Пока запущен DBD, ничего не открывается.",
    "Eine Station zurück (Pfeil nach links).":
        "На один шаг назад (стрелка влево).",
    "Weiter (Eingabe oder Pfeil nach rechts).":
        "Далее (Enter или стрелка вправо).",
    "Beendet die Einführung (Esc).":
        "Завершает знакомство с программой (Esc).",
    "Einführung geschlossen: Fehler an der Station {name}":
        "Знакомство с программой закрыто: ошибка на шаге {name}",
    "Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.":
        "Знакомство с программой: цель шага {name} не найдена – карточка стоит посередине.",
    "Willkommen bei Fog Scout":
        "Добро пожаловать в Fog Scout",
    "In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts.":
        "Примерно за две минуты вы увидите, что программа делает для вас. Ваши настройки при этом не меняются.",
    "Los geht’s":
        "Начнём",
    "Das meiste passiert von selbst":
        "Почти всё происходит само",
    "Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder aus. Hier siehst du, was gerade läuft.":
        "Просто запустите DBD. Fog Scout распознаёт карту, показывает её схему в игре и убирает после раунда. Здесь видно, что происходит сейчас.",
    "Du bestimmst, was im Spiel erscheint":
        "Вы решаете, что видно в игре",
    "In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben willst.":
        "В этом ряду вы включаете и выключаете элементы. Кнопкой «Расставить» их можно переместить куда угодно.",
    "Alle Karten zum Nachschauen":
        "Все карты под рукой",
    "Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene Kartenbilder hinzufügen.":
        "Щелчок по карте открывает её крупно. Можно отмечать избранные, писать заметки и добавлять свои изображения.",
    "Starke Szene? Drück {key}":
        "Удачный момент? Нажмите {key}",
    "{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. {recording}":
        "{key} отмечает место в записи и, если нужно, сразу сохраняет последние секунды как клип. {recording}",
    "Starke Szene? Merk sie dir":
        "Удачный момент? Отметьте его",
    "Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}":
        "Одна клавиша отмечает место в записи и, если нужно, сразу сохраняет последние секунды как клип. Она ещё не выбрана, это можно сделать в «Настройки → Горячие клавиши». {recording}",
    "Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.":
        "Запись пока выключена, включить её можно в «Настройки → Записи».",
    "Fog Scout nimmt deine Runden selbst auf.":
        "Fog Scout сам записывает ваши раунды.",
    "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.":
        "Ваши раунды записывает OBS, а Fog Scout подаёт ему сигнал.",
    "Clips schnell teilen":
        "Быстро поделиться клипом",
    "Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du dafür nicht.":
        "«Быстро поделиться»: обрежьте клип, скройте имена и сохраните. Большой редактор для этого не нужен.",
    "Sieh, wie es läuft":
        "Смотрите, как идут дела",
    "Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein.":
        "Раунды, карты, время ожидания и серии Fog Scout считает сам. Для точных убийств и побегов можно добавить данные матчей. Настроить их можно позже через «Справку».",
    "Nicht gefunden? Such danach":
        "Не нашли? Воспользуйтесь поиском",
    "Strg+F findet jede Einstellung, jede Seite und jede Map.":
        "Ctrl+F находит любую настройку, страницу и карту.",
    "Das war’s schon":
        "Вот и всё",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die Match-Daten und das Handbuch. {pages}":
        "Через «Справку» слева внизу это знакомство можно начать заново в любой момент. Там же есть инструкция по данным матчей и руководство. {pages}",
    "Kurze Einführung":
        "Краткое знакомство",
    "Hilfe":
        "Справка",
    "Einführung, Handbuch, Einrichtung und Kontakt.":
        "Знакомство с программой, руководство, настройка и контакты.",
    "Einführung starten":
        "Начать знакомство",
    "In rund zwei Minuten durch das Wichtigste.":
        "Самое важное примерно за две минуты.",
    "Für genaue Kills, Escapes und Bloodpoints.":
        "Для точных убийств, побегов и очков крови.",
    "Einrichtung nochmals starten":
        "Начать настройку заново",
    "Sprache, Overlay, Hotkeys und mehr.":
        "Язык, оверлей, горячие клавиши и другое.",
    "Handbuch":
        "Руководство",
    "Alles im Einzelnen, auf GitHub im Browser.":
        "Всё подробно, на GitHub в браузере (на английском).",
    "Fragen, Fehler und Ideen.":
        "Вопросы, ошибки и идеи.",
    "Die Seite liess sich nicht öffnen. Hier findest du sie: {url}":
        "Не удалось открыть страницу. Она находится здесь: {url}",
    "Bewegung im Fenster":
        "Движение в окне",
    "Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still.":
        "Для маленьких картинок в знакомстве с программой и плавного появления поиска. «Выкл.»: всё неподвижно.",
    "Wie Windows":
        "Как в Windows",
    "An":
        "Вкл.",
    # FSC-0094: the last page of the setup and the overview's one card
    "Weiteres einrichten":
        "Настроить остальное",
    "Alles hier ist freiwillig und geht auch später.":
        "Всё здесь необязательно, можно сделать и позже.",
    "Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin.":
        "Для точных убийств, побегов и очков крови. Инструкция проведёт по шагам.",
    "Anleitung öffnen …":
        "Открыть инструкцию …",
    "Öffnet die Anleitung für die Match-Daten.":
        "Открывает инструкцию по данным матчей.",
    "Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein.":
        "Каждый раунд записывается сам: через OBS или одним Fog Scout.",
    "Auswählen …":
        "Выбрать …",
    "Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.":
        "К настройкам записи: чем, куда и сколько.",
    "Mit OBS verbinden …":
        "Связать с OBS …",
    "Spotify, YouTube und ein KI-Dienst.":
        "Spotify, YouTube и сервис ИИ.",
    "Ansehen …":
        "Посмотреть …",
    "Zu den Diensten in den Einstellungen.":
        "К сервисам в настройках.",
    "In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach Administratorrechten.":
        "В каких регионах DBD ищет матчи. Только для этого Windows спрашивает права администратора.",
    "Regionen wählen …":
        "Выбрать регионы …",
    "Öffnet die Seite Server.":
        "Открывает страницу «Сервер».",
    "Genaue Kills und Escapes":
        "Точные убийства и побеги",
    "Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein paar Minuten.":
        "Цифры берутся со страницы статистики. Инструкция проведёт по шагам, это займёт несколько минут.",
    "Jetzt einrichten":
        "Настроить сейчас",
    "Nicht mehr zeigen":
        "Больше не показывать",
    "Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“.":
        "Подсказка больше не появится. Инструкция есть в разделе «Справка».",
    "Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.":
        "Подсказка больше не появится. Знакомство есть в разделе «Справка».",
    "Einführung fortsetzen?":
        "Продолжить знакомство?",
    "Es geht dort weiter, wo du aufgehört hast.":
        "Продолжится с того места, где вы остановились.",
    "Weitermachen":
        "Продолжить",
    "Zeigt die nächste Station der Einführung.":
        "Показывает следующий шаг знакомства.",
    "Neu: kurze Einführung":
        "Новое: короткое знакомство",
    "In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts.":
        "Самое важное примерно за две минуты. Ваши настройки не изменятся.",
    "Zeigen":
        "Показать",
    "Startet die Einführung.":
        "Начинает знакомство.",
    "Zieh es, wohin du willst":
        "Перетащите куда угодно",
    "Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten rücken das gewählte Element genau zurecht.":
        "Нажмите «Расставить» и перетаскивайте элементы здесь, в предпросмотре, или прямо в игре. Стрелки точно сдвигают выбранный элемент.",
    "Schneller Platz, passende Grösse":
        "Быстрое место, нужный размер",
    "Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du gleich dort ein.":
        "В разделе «Быстрое место» один щелчок ставит выбранный элемент на место. Там же настраиваются размер и непрозрачность.",
    "Jedes Element, wie du es magst":
        "Каждый элемент на ваш вкус",
    "Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, welche Zeilen du siehst.":
        "Выберите элемент вверху, и здесь появятся его настройки. Например, какие строки показывать в системных данных.",
    "Alles auf einmal, ohne Risiko":
        "Всё сразу и без риска",
    "Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück.":
        "Шаблон заново расставляет все элементы. Если не понравится, «Отменить» вернёт всё как было.",
    "Schnell zur richtigen Karte":
        "Быстро к нужной карте",
    "Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die zuletzt gespielten Maps oder einen Realm.":
        "Хватит пары букв, Enter покажет первое совпадение в игре. Рядом можно оставить только избранное, последние сыгранные карты или один мир.",
    "Deine Notiz spielt mit":
        "Ваша заметка всегда с вами",
    "Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der Karte.":
        "Откройте карту и запишите, что хотите запомнить. В следующем раунде на ней это будет в игре под картой.",
    "Karten nach deinem Geschmack":
        "Карты на ваш вкус",
    "Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes Bild.":
        "Здесь выбирается стиль всех карт. Кнопка «Добавить изображение карты…» внизу страницы позволяет взять своё изображение.",
    "Nach der ersten Runde geht es los":
        "Всё начнётся после первого раунда",
    "Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu.":
        "Тогда здесь будет сразу видно, как идут дела. «Подробнее» открывает больше о каждой части.",
    "Vom Überblick ins Detail":
        "От обзора к подробностям",
    "„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder einen Killer zeigt nur diese Runden.":
        "«Подробнее» открывает больше о диаграмме, «Обзор» возвращает назад. Щелчок по карте или убийце оставляет только эти раунды.",
    "Nur die Runden, die du meinst":
        "Только нужные раунды",
    "Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region.":
        "Период и роль выбираются сразу. В «Фильтрах» есть ещё: например, убийца, карта и регион.",
    "Deine Rekorde":
        "Ваши рекорды",
    "Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde.":
        "В разделе «Рекорды» собраны ваши самые длинные серии, лучшая неделя и самый долгий раунд.",
    "Noch mehr mit Match-Daten":
        "Ещё больше с данными матчей",
    "Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt durch.":
        "С ними видны ещё навыки и очки крови. «Справка» → «Настроить данные матчей» проведёт вас шаг за шагом.",
    "„{page}“ kurz vorstellen?":
        "Коротко о разделе «{page}»?",
    "Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.":
        "Самое важное на этой странице за минуту. Позже это можно найти и в «Справке».",
    "Nicht jetzt":
        "Не сейчас",
    "Nie mehr fragen":
        "Больше не спрашивать",
    "Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.":
        "На этой странице больше не спросит. Знакомство есть в «Справке».",
    "Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.":
        "Больше не спросит ни на одной странице. Все знакомства есть в «Справке».",
    "Einführung: {page}":
        "Знакомство: {page}",
    "Stellt die Seite „{page}“ kurz vor.":
        "Коротко рассказывает о странице «{page}».",
    "Schneiden auf der Zeitleiste":
        "Монтаж на шкале времени",
    "Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den markierten Clip.":
        "Потяните за начало или конец клипа, чтобы укоротить его. «Разрезать» делит его на позиции воспроизведения, «Удалить» убирает выбранный клип.",
    "Klick ins Bild":
        "Щёлкните по изображению",
    "Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort.":
        "Щелчок по свободному месту открывает меню. Область цензуры, текст, стрелка или прямоугольник появятся именно там.",
    "Abspielen, Anfang und Ende":
        "Просмотр, начало и конец",
    "Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir den ganzen Schnitt an.":
        "Пробел запускает и останавливает воспроизведение. Рядом можно задать начало и конец клипа и посмотреть весь монтаж.",
    "Alles Weitere unter „Mehr“":
        "Всё остальное — в «Ещё»",
    "In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am schnellsten mit der Suche (Strg+F).":
        "В колонке справа есть «Цензура», «Текст и зум» и «Звук». Всё остальное — в «Ещё», быстрее всего через поиск (Ctrl+F).",
    "Fertig? Dann exportieren":
        "Готово? Тогда экспорт",
    "Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ sichert nur das Projekt zum Weiterarbeiten.":
        "Выберите, для чего клип, например Discord или YouTube. Fog Scout сделает подходящее видео. «Сохранить» сохраняет только проект, чтобы продолжить позже.",
    "Stellt den Editor in einer Minute vor.":
        "Знакомит с редактором за минуту.",
    "Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).":
        "Самое важное за минуту. Позже это можно найти и в разделе «Сочетания клавиш» (клавиша ?).",
    "Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.":
        "В редакторе больше не спросит. Знакомство есть в разделе «Сочетания клавиш» (клавиша ?).",
    "Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter „Hilfe“.":
        "Больше нигде не спросит. Это знакомство есть в разделе «Сочетания клавиш» (клавиша ?), все остальные — в главном окне в «Справке».",
    # FSC-0100: Fog Scout's own profile and scene collection in OBS
    "Einrichtung in OBS":
        "Настройка в OBS",
    "Einrichtung in OBS:":
        "Настройка в OBS:",
    "Meine Einrichtung behalten":
        "Оставить мою настройку",
    "Eigenes Profil anlegen":
        "Создать отдельный профиль",
    "Meine behalten":
        "Оставить мою",
    "Eigenes Profil":
        "Отдельный профиль",
    "Zurück zu meiner OBS-Einrichtung":
        "Вернуться к моей настройке OBS",
    "Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht.":
        "С отдельным профилем ваши сцены и настройки не меняются. Записывается окно DBD: выберите в DBD «Оконный полноэкранный», в обычном полноэкранном режиме запись не работает.",
    "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.":
        "Действует со следующего нажатия «Настроить OBS». У отдельного профиля «Fog Scout» своя коллекция сцен. OBS переходит на него вместе с DBD и потом возвращается, но никогда во время записи или трансляции.",
    "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ bleibt in OBS liegen, löschen kannst du es dort.":
        "OBS снова использует прежние профиль и коллекцию сцен. Профиль «Fog Scout» остаётся в OBS, удалить его можно там.",
    "Richte das eigene Profil in OBS ein …":
        "Настраиваю отдельный профиль в OBS …",
    "Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück.":
        "Профиль «Fog Scout» настроен. OBS переходит на него при запуске DBD и потом возвращается.",
    "OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück.":
        "OBS сейчас использует профиль «Fog Scout» и вернётся обратно после DBD.",
    "Fog Scout hat OBS geöffnet": "Fog Scout открыл OBS",
    "Deine Runden werden aufgenommen.": "Ваши раунды записываются.",
    "OBS nutzt das Profil „Fog Scout“.":
        "OBS использует профиль «Fog Scout».",
    "OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. Klicke danach noch einmal auf „OBS einrichten“.":
        "OBS сейчас записывает, ведёт трансляцию или хранит последние секунды. В это время Fog Scout не меняет профиль. После этого снова нажмите «Настроить OBS».",
    "Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein.":
        "В OBS вручную выбрано другое, так и останется. «Настроить OBS» снова включит отдельный профиль.",
    "Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst.":
        "Вашего прежнего профиля или коллекции сцен в OBS больше нет. Выберите их в самом OBS.",
    "Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an.":
        "Профиля «Fog Scout» в OBS больше нет. «Настроить OBS» создаст его заново.",
    "Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert.":
        "Не удалось настроить отдельный профиль. Ваша настройка в OBS не изменилась.",
    "Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist.":
        "Fog Scout не может запомнить вашу настройку, поэтому OBS остаётся как есть.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“.":
        "OBS недоступен. Откройте OBS и снова нажмите «Настроить OBS».",
    "OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen.":
        "OBS снова использует вашу настройку. Профиль «Fog Scout» остаётся в OBS.",
    "In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung.":
        "В OBS ещё работает буфер повтора. Остановите его в OBS, тогда OBS вернётся к вашей настройке.",
    "Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.":
        "Источник «{name}» — не захват окна. Переименуйте его в OBS, тогда Fog Scout создаст новый.",
    "OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist.":
        "OBS вернётся к вашей настройке, как только закончит запись и будет доступен.",
    "Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Отдельный профиль доступен, только когда записывает OBS. Сначала выберите «Записывать с помощью: OBS».",
    # FSC-0100: OBS is somewhere else while ours is chosen
    "OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein.":
        "В OBS выбран не профиль «Fog Scout». «Настроить OBS» снова включит его.",
    "Aufgenommen wird, was du in OBS selbst eingerichtet hast.":
        "Записывается то, что настроено в самом OBS.",
    # FSC-0100: Fog Scout opens OBS itself
    "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.":
        "Меняет в настройках OBS только одно: включает сервер WebSocket. Для этого OBS нужно один раз закрыть. Затем Fog Scout открывает OBS и подключается.",
    # FSC-0100: the guided set-up and its trial recording
    "Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein.":
        "На этом порту отвечает не OBS. Нажмите «Настроить OBS» или введите порт вручную.",
    "Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter.":
        "Проба стала настоящей записью, она продолжается.",
    "Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt.":
        "Вы используете OBS и для другого? С отдельным профилем ваши сцены и настройки останутся нетронутыми.",
    "Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner.":
        "Диск для записей почти заполнен. Освободите место или выберите другую папку.",
    "Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein.":
        "Пароль не подходит к OBS. Нажмите «Настроить OBS» или введите его вручную.",
    "Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner.":
        "Папка для записей недоступна. Подключите диск или выберите другую папку.",
    "Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen.":
        "Не удалось настроить звук в OBS. Поэтому Fog Scout ничего не записал.",
    "Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner nächsten Runde.":
        "Буфер повтора OBS работает, и проба может ему помешать. Вместо неё Fog Scout проверит файл вашего следующего раунда.",
    "Die Einrichtung läuft noch. Klicke danach noch einmal.":
        "Настройка ещё идёт. Нажмите ещё раз после неё.",
    "Die Probe ging nicht. Mehr dazu steht im Log.":
        "Проба не удалась. Подробности в журнале.",
    "Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder.":
        "Проба пуста или не читается. Выберите в OBS другой кодировщик: «Настройки → Вывод».",
    "Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal.":
        "Проба чёрная. Переключите DBD в режим «Оконный полноэкранный» и нажмите ещё раз.",
    "Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen.":
        "Проба уже закончилась, и OBS тем временем записывает другое. Её файл остаётся на месте.",
    "Die Probe wurde unterbrochen. Klicke noch einmal.":
        "Проба была прервана. Нажмите ещё раз.",
    "Die Probeaufnahme läuft …":
        "Идёт пробная запись…",
    "Die Probedatei bleibt liegen: {file}":
        "Пробный файл остаётся на месте: {file}",
    "Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Discord и ваш микрофон записываются, только если вы включите их здесь. Все участники разговора должны согласиться на запись.",
    "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.":
        "Одно окно проведёт вас через всё: папка, звук, подключение и пробная запись.",
    "Es läuft gerade eine Aufnahme. Klicke danach noch einmal.":
        "Сейчас идёт запись. Нажмите ещё раз после неё.",
    "Fertig. OBS nimmt auf, Bild und Tonspuren sind da.":
        "Готово. OBS записывает, изображение и аудиодорожки есть.",
    "Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft.":
        "Готово. OBS записывает. Изображение и звук игры будут проверены при следующем запуске DBD.",
    "Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Fog Scout сейчас записывает без OBS. Сначала выберите «Записывать с помощью: OBS».",
    "Fog Scout prüft die Probe …":
        "Fog Scout проверяет пробу…",
    "In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner.":
        "В папку для записей нельзя ничего записать. Выберите другую папку.",
    "In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“.":
        "В пробе не хватает звука: есть {got} из {want} аудиодорожек. Проверьте аудиодорожки в OBS: «Настройки → Вывод».",
    "Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird.":
        "Сначала нажмите «Настроить OBS», чтобы создать отдельный профиль.",
    "Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port und Passwort hier eintragen und testen.":
        "Только если это не получается, вручную: включите сервер в OBS («Сервис → Настройки сервера WebSocket»), введите здесь порт и пароль и проверьте.",
    "OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht. Läuft sie in OBS noch, kannst du sie auch dort stoppen.":
        "OBS больше не отвечает. Fog Scout остановит пробу, как только это снова станет возможно. Если она ещё идёт в OBS, вы можете остановить её и там.",
    "In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal.":
        "В вашем OBS есть собственные источники звука, которые могут записывать ваш голос или Discord: {names}. Fog Scout не отключает их, в ваших раундах тоже. Если это вас устраивает, нажмите ещё раз.",
    "Mit eigenem Profil sind sie nie dabei.":
        "С отдельным профилем их в записи нет никогда.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal.":
        "OBS недоступен. Откройте OBS и нажмите ещё раз.",
    "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\nUnter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\nEmpfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme.":
        "Записывает OBS, Fog Scout запускает и останавливает запись в каждом раунде.\nВ разделе «Подключения → OBS → Настроить» окно проведёт вас через всё и в конце сделает пробную запись.\nРекомендуется: формат MKV или гибридный MP4, захват окна вместо захвата игры.",
    "OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt.":
        "OBS записывает. Проверить пробу нельзя, потому что нет ffmpeg.",
    "OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal.":
        "OBS сейчас сам ведёт запись. Остановите её в OBS и нажмите ещё раз.",
    "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.":
        "OBS записывает не больше пяти секунд. Fog Scout проверяет файл и удаляет его.",
    "OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein.":
        "OBS записывает в другую папку. Укажите в OBS вашу папку для записей: «Настройки → Вывод».",
    "OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen.":
        "OBS не начинает запись, чаще всего из-за кодировщика. Выберите в OBS другой: «Настройки → Вывод».",
    "OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal.":
        "OBS сейчас ведёт трансляцию или использует виртуальную камеру. Нажмите ещё раз после этого.",
    "Probe aufnehmen":
        "Записать пробу",
    "Schalte die Aufnahme ein und wähle, wohin die Videos kommen.":
        "Включите запись и выберите, куда сохранять видео.",
    "Während einer Runde gibt es keine Probeaufnahme.":
        "Во время раунда пробной записи не бывает.",
    "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.":
        "«Настроить звук в OBS» выключено: проба запишет то, что вы сами настроили в OBS, возможно, и ваш микрофон.",
    # FSC-0094: the chapter of the recordings
    "OBS oder Fog Scout nimmt auf":
        "Записывает OBS или Fog Scout",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden sein.":
        "OBS даёт больше выбора, Fog Scout не требует второй программы. Выбрать можно в «Настройки → Записи». Если вы записываете голоса, например из Discord или со своего микрофона, все участники разговора должны быть согласны.",
    "Jede Runde zum Nachschauen":
        "Каждый раунд можно пересмотреть",
    "Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du wechselst zwischen Kacheln und Liste.":
        "Щелчок по раунду открывает его в плеере прямо здесь. Фильтры и сортировка помогут вам найти нужный, а вид переключается между плитками и списком.",
    "Hier landen deine Clips":
        "Здесь собираются ваши клипы",
    "Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden es sind, stellst du unter Einstellungen → Aufnahmen ein.":
        "То, что вы сохраняете клавишей {key}, попадает на вкладку «Клипы», как и клипы из редактора. Сколько это секунд, задаётся в «Настройки → Записи».",
    "Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten Sekunden speichert, wählst du unter Einstellungen → Hotkeys.":
        "Все ваши клипы попадают на вкладку «Клипы», в том числе из редактора. Клавишу, которая сразу сохраняет последние секунды, можно выбрать в «Настройки → Горячие клавиши».",
    "Behalten, was dir wichtig ist":
        "Сохраните то, что вам важно",
    "Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein.":
        "Когда места становится мало, Fog Scout удаляет старые раунды. Раунд, отмеченный звёздочкой в плеере («Сохранять»), всё равно останется. Сколько места можно занять, задаётся в «Настройки → Записи».",
    # FSC-0135: an introduction for every page
    "Welche Map läuft gerade?":
        "Какая карта сейчас?",
    "Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst du sie selbst.":
        "Это всегда в самом верху. Если карта не распозналась, поможет «Сканировать». Кнопкой «Выбрать карту…» вы выберете её сами.",
    "Ist alles bereit?":
        "Всё готово?",
    "Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst.":
        "Распознавание, запись, ПК и сервер собраны здесь. Если что-то не работает, вы увидите это сначала здесь.",
    "Schnell ein und aus":
        "Быстро включить и выключить",
    "Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen.":
        "Здесь самое важное переключается сразу, не нужно искать в настройках.",
    "Dein Tag auf einen Blick":
        "Ваш день одним взглядом",
    "Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs.":
        "Здесь Fog Scout считает ваши сегодняшние раунды. Ниже стоят последние раунды и показатели ПК.",
    "Wer hält länger durch?":
        "Кто продержится дольше?",
    "Erklärung":
        "Пояснение",
    "Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du „Seite wechseln“. Die längere Chase bekommt den Punkt.":
        "Сначала включите «В игре» в самом верху. «Начать погоню» запускает часы, а когда выживший упал, нажмите «Сменить сторону». Очко получает более долгая погоня.",
    "Im Spiel mit Tasten":
        "В игре — клавишами",
    "Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen.":
        "Щёлкните по маленькому полю на кнопке и нажмите свою клавишу. Так вы управляете часами, не выходя из DBD.",
    "Die Tafel im Spiel":
        "Табло в игре",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier.":
        "Его включает переключатель «В игре» в самом верху. Место, размер и непрозрачность выбираются здесь.",
    "Vier Timer, deine Wahl":
        "Четыре таймера на выбор",
    "Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit.":
        "Щёлкните по названию и выберите, что он отсчитывает: защиту после снятия с крюка, навык или своё время.",
    "Ein Tastendruck genügt":
        "Достаточно одной клавиши",
    "Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer.":
        "Щёлкните по маленькому полю справа и нажмите свою клавишу. Если в самом верху включено «В игре», она запускает таймер.",
    "Manches geht von selbst":
        "Кое-что происходит само",
    "Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die Hook-Stufen zeigen lassen.":
        "По желанию таймер запускается, как только кого-то сняли с крюка. За убийцу можно показывать и стадии крюка.",
    "Die Timer im Spiel":
        "Таймеры в игре",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier.":
        "Их включает переключатель «В игре» в самом верху. Место, вид и размер выбираются здесь.",
    "Stell ein Team zusammen":
        "Соберите команду",
    "Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst du ihn oder nimmst ihn heraus.":
        "Щёлкните по месту и выберите ниже навык, двойной щелчок поставит его. Правой кнопкой его можно скопировать или убрать.",
    "Wer repariert mit wem?":
        "Кто с кем чинит?",
    "Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator.":
        "Щелчок по букве рядом с «Выживший» делит команду. Одинаковая буква означает один и тот же генератор.",
    "Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum Beispiel Heilen.":
        "Навыки отсортированы по тому, насколько они меняют результат. Выше вы выбираете, о чём речь, например о лечении.",
    "Das Ergebnis":
        "Результат",
    "Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den Unterschied.":
        "Большое число пересчитывается при каждом изменении. «Запомнить для сравнения» сохраняет текущее состояние, и вы видите разницу.",
    "Gute Builds behalten":
        "Сохраняйте удачные билды",
    "„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück.":
        "«Сохранить билд» откладывает всё, «Мои билды» возвращает.",
    "Wo soll DBD suchen?":
        "Где DBD искать матчи?",
    "Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto länger kann die Suche dauern.":
        "На каждой плитке ваш пинг. Щёлкните по регионам, где хотите играть. Чем их меньше, тем дольше может идти поиск.",
    "Erst anwenden, dann gilt es":
        "Действует после применения",
    "Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt.":
        "Windows попросит вашего согласия. Затем перезапустите DBD, чтобы выбор подействовал.",
    "Alles wieder wie vorher":
        "Всё как раньше",
    "„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen.":
        "«Разрешить все» отменяет выбор. Тогда DBD снова ищет во всех регионах.",
    "Nach Themen geordnet":
        "По темам",
    "Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist.":
        "Выберите здесь раздел. Если хватает места, рядом видно, что установлено.",
    "Ein Wort genügt":
        "Достаточно одного слова",
    "Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert hast.":
        "Введите, что ищете, и останутся только подходящие строки. Кнопка рядом показывает, что вы изменили.",
    "Was hast du geändert?":
        "Что вы изменили?",
    "Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start.":
        "Эта кнопка показывает только строки, где установлено не то, что при первом запуске.",
    "Damit nichts verloren geht":
        "Чтобы ничего не пропало",
    "„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen neuen PC. Aufnahmen und Clips sind nicht dabei.":
        "«Сохранить…» складывает раунды, данные матчей, настройки и свои карты в один файл, например для нового ПК. Записи и клипы туда не входят.",
    "Was Fog Scout gemacht hat":
        "Что сделал Fog Scout",
    "Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten.":
        "Здесь каждое распознавание и каждое сообщение со временем, самое новое внизу.",
    "Nur das, was du suchst":
        "Только то, что вы ищете",
    "Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen.":
        "Кнопки показывают один вид строк, например ошибки. Рядом можно искать по слову.",
    "Etwas klappt nicht?":
        "Что-то не работает?",
    "„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest du unter „Hilfe“ → „Kontakt“.":
        "«Копировать диагностику» собирает то, что помогает найти ошибку. Вставьте это в сообщение, написать нам можно через «Справка» → «Контакты».",
    "Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.":
        "Остальные страницы коротко расскажут о себе при первом открытии, по одной за запуск.",
    "Jede Seite hat dort auch eine eigene kurze Einführung.":
        "У каждой страницы там есть и своё короткое знакомство.",
    "Verbinden": "Подключить",
    "Was ist neu": "Что нового",
    "Die Neuerungen dieser Version und der früheren.": "Новое в этой и прежних версиях.",
    "Ausserdem": "Кроме того",
    "Frühere Versionen": "Прежние версии",
    "Fog Scout {version} ist installiert": "Fog Scout {version} установлен",
    "Später findest du das unter „Hilfe“.": "Позже вы найдёте это в разделе «Справка».",
    # FSC-0127: the sound of our own profile in OBS
    "In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter „Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus.":
        "В OBS не выбран микрофон, поэтому вашего голоса нет в записях. Выберите его в OBS: «Настройки → Аудио → Микрофон/дополнительный звук».",
    "„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.":
        "«Прочий звук рабочего стола» записывает и Discord, хотя «Discord» выключен.",
    # FSC-0125
    "nur mit weiteren Survivorn am selben Generator": "только с другими Выжившими у того же генератора",
    "nach der Performance, solange sie wirkt": "после выступления, пока оно действует",
    "nach einem Kick": "после удара по генератору",
    "an den drei Generatoren, die am nächsten beieinander stehen":
        "у трёх генераторов, стоящих ближе всего друг к другу",
    "nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung":
        "после очищенного или освящённого тотема, до следующего ранения",
    "nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung":
        "после очищенного или освящённого Hex-тотема, до следующего ранения",
    "{s} s lang nach einem gemeinsam fertigen Generator": "{s} с после генератора, починенного вместе",
    "nur mit Great Skill Checks in Folge": "только при отличных проверках подряд",
    "nach der Invocation im Keller": "после призыва в подвале",
    "mit allen Tokens aus Truhen": "со всеми жетонами из сундуков",
    "mit allen Tokens aus Befreiungen": "со всеми жетонами за снятие с крюка",
    "nur bei verfehlten Skill Checks": "только при проваленных проверках",
    "nach der Performance, nur bei den anderen": "после выступления, только для остальных",
    "Bedingung: {what}": "Условие: {what}",
    "Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken.":
        "Выберите, с чем это должно помочь. Число показывает, сколько выбранных навыков там действует.",
    "Gilt immer.": "Действует всегда.",
    "Was die Perks tun": "Что делают навыки",
    "Quellen und Regeln": "Источники и правила",
    "Füllen": "Заполнить",
    "Tauschen": "Заменить",
    "Eingesetzt ({n})": "Вставлено ({n})",
    "Getauscht": "Заменено",
    "{new} statt {old}": "{new} вместо {old}",
    "Alle Annahmen": "Все допущения",
    "{name} spart am meisten: {t}.": "Больше всего экономит {name}: {t}.",
    "{name} hilft am meisten: {t}.": "Больше всего помогает {name}: {t}.",
    "Keiner der gewählten Perks hilft hier.": "Ни один из выбранных навыков здесь не помогает.",
    "Der Killer kostet {t}, das meiste durch {what}.": "Убийца отнимает {t}, главная причина: {what}.",
    "Der Killer kostet {t}.": "Убийца отнимает {t}.",
    "{name} bremst am meisten: {t}.": "Больше всего мешает {name}: {t}.",
    "Freie Perk-Plätze beim Killer: {n}.": "Свободных мест для навыков у Убийцы: {n}.",
    "Freie Perk-Plätze bei den Survivorn: {n}.": "Свободных мест для навыков у Выживших: {n}.",
    "Annahmen, die dieses Ergebnis am meisten ändern": "Допущения, сильнее всего меняющие этот результат",
    "So viele Builds zählen mit.": "Столько сборок учитывается.",
    "Setzt die Builds zurück auf den Stand davor.": "Возвращает сборки к прежнему состоянию.",
    "Freie Plätze des Killers füllen ({n})": "Заполнить места Убийцы ({n})",
    "{name} bringt hier wenig": "{name} здесь почти не помогает",
    "gerechnet mit {n} ({what})": "в расчёте: {n} ({what})",
    "den Kick an jedem Generator": "удар по каждому генератору",
    "die {n} Kicks an jedem Generator": "удары по каждому генератору ({n})",
    "Ohne Wirkung auf „{area}“": "Не влияет: «{area}»",
    "Sie wirken anderswo.": "Они действуют в других областях.",
    "Nicht berechnet": "Не рассчитано",
    "Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl.":
        "Не влияют на скорость или время, либо нет подтверждённого числа.",
    "ändert hier nichts": "здесь ничего не меняет",
    "Freie Survivor-Plätze füllen ({n})": "Заполнить места Выживших ({n})",
    "Freie Plätze von Survivor {i} füllen ({n})": "Заполнить места Выжившего {i} ({n})",
    "{name} zählt nur halb": "{name} считается наполовину",
    "{name} zählt nur zu {p} %": "{name} считается лишь на {p} %",
    "{name} ist der grössere Bonus.": "{name} даёт больший бонус.",
    "Setzt {new} an die Stelle von {old} bei {who}.": "Ставит {new} вместо {old}: {who}.",
    "{name} wirkt hier nicht": "{name} здесь не действует",
    "Öffnet den Bereich „{area}“.": "Открывает область «{area}».",
    "zählt hier nur zu {p} %": "здесь считается лишь на {p} %",
    "So viele der gewählten Perks wirken hier: {n}": "Выбранных навыков, действующих здесь: {n}",
    "Mit {v}: {t} schneller": "При {v}: быстрее на {t}",
    "Mit {v}: {t} langsamer": "При {v}: медленнее на {t}",
    "Gute Perks für „{area}“: {a} wird {b}.": "Хорошие навыки, «{area}»: {a} станет {b}.",
    "Es wirkt bei „{area}“: {row} {b} statt {a}.": "Действует в области «{area}»: {row} {b} вместо {a}.",
    "Rechnet …": "Идёт расчёт …",
    "Für diese Builds gibt es hier nichts vorzuschlagen.": "Для этих сборок здесь нечего предложить.",
    "Für die freien Plätze gibt es hier keinen Perk, der hilft.": "Для свободных мест здесь нет навыка, который поможет.",
    "{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.":
        "{who}: свободных мест больше нет. Выберите свободное место у другого Выжившего.",
    "{name} stattdessen: {a} wird {b}.": "{name} вместо него: {a} станет {b}.",
    "Setzt diese Perks ein:": "Вставляет эти навыки:",
    "Nur was hier wirkt": "Только то, что действует здесь",
    "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.":
        "Открывает внизу все допущения: проверки, удары, путь, убывающую отдачу и пример. Ещё один щелчок закрывает их.",
    "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.":
        "Открывает внизу таблицу со всеми результатами и сохранённым сравнением рядом. Ещё один щелчок закрывает её.",
    "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.":
        "Открывает внизу, из чего складывается каждое число: источник, значение, вес и условие. Ещё один щелчок закрывает.",
    "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.":
        "Открывает внизу описания выбранных навыков, действующих на генераторы. Ещё один щелчок закрывает их.",
    "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.":
        "Открывает внизу, какой один навык следующим поможет каждой стороне больше всего. Ещё один щелчок закрывает.",
    "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.":
        "Открывает внизу случайный выбор: случайный Убийца или случайные навыки. Ещё один щелчок закрывает его.",
    "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.":
        "Открывает внизу, откуда взяты значения и по каким правилам ведётся расчёт. Ещё один щелчок закрывает.",
    'ein gemerkter Kasten ist nicht lesbar':
        'одну из сохранённых областей не удаётся прочитать',
    'die Bildgrösse ist nicht bekannt':
        'размер изображения неизвестен',
    'auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden':
        'на кадрах видно слишком мало, чтобы найти область игры',
    'die Spielfläche liegt nicht in der Mitte des Bilds':
        'область игры расположена не по центру кадра',
    'die Spielfläche ist sehr klein':
        'область игры очень мала',
    'ffmpeg konnte das Bild nicht lesen':
        'ffmpeg не смог прочитать изображение',
    'ffmpeg konnte das Bild nicht verdecken':
        'ffmpeg не смог закрыть области на изображении',
    'die Festplatte ist voll':
        'диск заполнен',
    'Namen liessen sich nicht verdecken: {why}':
        'не удалось скрыть имена: {why}',
    'Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen':
        'не удалось скрыть имена: {why}. Экспортируйте видео в редакторе клипов со своими областями',
    'wartet, bis DBD geschlossen ist (Namen verdecken)':
        'ожидание, пока DBD не будет закрыта (скрытие имён)',
    'zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen':
        'на {drive} мало места для копии со скрытыми именами',
    'YouTube: bereitet den Upload vor (Namen verdecken)':
        'YouTube: подготовка загрузки (скрытие имён)',
    'Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind.':
        'Пока загрузки на YouTube ожидают, «Скрыть имена» и сохранённые области тоже остаются такими, как сейчас.',
    '{a} bis {b}':
        '{a}–{b}',
    'Verdeckt hochladen':
        'Скрыть и загрузить',
    'Runde auf YouTube hochladen':
        'Загрузить раунд на YouTube',
    'Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.':
        'Действует и для загрузок на YouTube: список выживших, имя вверху по центру и ваши области.',
    'Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.':
        'Раунды загружаются со скрытыми именами. На экране результатов и в лобби имена остаются читаемыми.',
    '„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.':
        '«Скрыть имена» включено. Перед загрузкой Fog Scout создаёт копию, в которой закрыты список выживших, имя вверху по центру и ваши области.\n\nЭто займёт примерно {minutes} мин, только пока DBD закрыта. Копия займёт примерно {size} ГБ и будет удалена после загрузки.\n\nИмена на экране результатов и в лобби останутся читаемыми. Вырежьте эти части заранее, если их не должно быть видно.',
    # FSC-0130: a preview slower than real time
    "Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip und lade ihn selbst hoch.":
        "Не загружено: в {file} могут читаться имена. Проверьте клип и загрузите его сами.",
    "Die Survivor-Liste und der Name oben sind darin verdeckt.":
        "Список выживших и имя вверху в нём закрыты.",
    "Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.":
        "Слишком медленно для реального времени: изображение идёт дальше медленнее и без звука, на экспорт это не влияет.",
    "Standard von Windows":
        "По умолчанию в Windows",
    "{name} (nicht angeschlossen)":
        "{name} (не подключён)",
    "Welches Mikrofon":
        "Какой микрофон",
    "Ein Wechsel gilt sofort, auch mitten in der Aufnahme.":
        "Смена действует сразу, даже во время записи.",
    "{what} (nach dem Spiel)":
        "{what} (после игры)",
    "wartet auf YouTube":
        "ждёт YouTube",
    "lädt hoch, {pct} %":
        "загрузка, {pct} %",
    "{n} Videos warten":
        "Видео в очереди: {n}",
    "1 Video wartet":
        "1 видео в очереди",
    "Nimmt das Video aus der Warteschlange. Die Datei bleibt.":
        "Убирает видео из очереди. Файл остаётся.",
    "YouTube-Einstellungen":
        "Настройки YouTube",
    "ist auf YouTube, die Playlist fehlt noch":
        "уже на YouTube, осталось добавить в плейлист",
    "wartet, bis sein Aufnahmeordner wieder gewählt ist":
        "ждёт, пока снова не будет выбрана его папка записей",
    "wartet":
        "ожидает",
    "Namen werden verdeckt":
        "имена будут скрыты",
    "Export läuft weiter": "Экспорт продолжается",
    "Der Clip wird auch ohne das Fenster fertig: {files}": "Клип будет готов и без этого окна: {files}",
    "Hier stehen deine Clips und Runden, bis sie auf YouTube sind.": "Здесь видны ваши клипы и раунды, пока они не загружены на YouTube.",
    "Kein Video wartet":
        "Нет ожидающих видео",
    "Jetzt hochladen":
        "Загрузить сейчас",
    "kommt gleich dran":
        "сейчас начнётся",
    "Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann deinen Ping erhöhen und etwas Leistung kosten.":
        "Загружает сразу только это видео, даже в лобби и во время раунда. Это может повысить пинг и немного снизить производительность.",
    "Hält diesen Upload an, bis Lobby und Runde vorbei sind.":
        "Приостанавливает эту загрузку, пока не закончатся лобби и раунд.",
    "Während einer Runde lädt Fog Scout nur hoch, was du selbst startest.":
        "Во время раунда Fog Scout загружает только то, что вы запустите сами.",
    "Rechner zurückgesetzt":
        "Калькулятор сброшен",
    "Alle Builds sind leer, die Annahmen stehen auf den Startwerten.":
        "Все билды пусты, допущения вернулись к исходным значениям.",
    "{name} kopieren":
        "Копировать: {name}",
    "{name} einfügen":
        "Вставить: {name}",
    "{name} eingefügt.":
        "Вставлено: {name}.",
    "Einfügen":
        "Вставить",
    "Ganzen Build kopieren":
        "Копировать весь билд",
    "Build von Survivor {n}":
        "билд Выжившего {n}",
    "Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V.":
        "Копирует весь билд. Отдельные навыки: правый щелчок или Ctrl+C, вставка: Ctrl+V.",
    "{name} kopiert.": "Скопировано: {name}.",
    "Fünf Generatoren, wie aufgeteilt": "Пять генераторов, по группам",
    "fünf, wie aufgeteilt": "пять, по группам",
    "Ein Generator, allein": "Один генератор, в одиночку",
    "ein Generator, allein": "один генератор, в одиночку",
    "ein Generator, zu {n}.": "один генератор, {n} чел.",
    "An getrennten Generatoren: {groups}.": "У разных генераторов: {groups}.",
    "Repariert mit {names}": "Чинит вместе: {names}",
    "Generator {letter}": "Генератор {letter}",
    "Klick: wer mit wem repariert.": "Щелчок: кто с кем чинит.",
    "Team aufteilen: {how}": "Разделить команду: {how}",
    "Alle zusammen": "Все вместе",
    "Jeder allein": "Каждый в одиночку",
    "Ohne {name} zählt {other} mehr: {a} % statt {b} %.": "Без {name} сильнее считается {other}: {a} % вместо {b} %.",
    "Reihenfolge – das Stärkste zählt ganz:": "Порядок – сильнейшее считается полностью:",
    "allein": "в одиночку",
    "Repariert allein": "Чинит в одиночку",
    # FSC-0132: a folder of their own for farming rounds
    "Farming-Laufwerk nicht angeschlossen.":
        "Диск для фарм-записей не подключён.",
    "Farming: {size} frei":
        "Фарм: свободно {size}",
    "Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Диск для фарм-записей не подключён — фарм-раунды пока остаются в обычной папке записей и будут перемещены позже.",
    "Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.":
        "Нет места на диске для фарм-записей — {file} пока остаётся в обычной папке записей.",
    "Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.":
        "Нет места в обычной папке записей — {file} пока остаётся в папке для фарма.",
    "{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.":
        "{file} слишком велик для диска фарм-записей (FAT32: не больше 4 ГБ на файл) и остаётся на месте.",
    "{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.":
        "Не удалось переместить {file}, файл остаётся на месте. Fog Scout попробует снова после следующего запуска.",
    "Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das Laufwerk, nicht der Buchstabe.":
        "Фарм-раунды попадают в эту папку, в том числе на другом диске. После раунда Fog Scout копирует их туда, проверяет копию и только потом удаляет оригинал. Прежние фарм-раунды остаются на месте. Запоминается сам диск, а не его буква.",
    "Ordner für Farming-Runden wählen …":
        "Выбрать папку для фарм-раундов …",
    "Zurück zum Unterordner":
        "Вернуть подпапку",
    "Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden wieder in den Unterordner „Farming“.":
        "Это была папка для фарм-раундов. Теперь сюда попадают все раунды, а фарм-раунды снова в подпапку «Farming».",
    "Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.":
        "Папка записей и папка для фарм-раундов не должны лежать одна в другой. Выберите другую папку.",
    "Ordner für Farming-Runden":
        "Папка для фарм-раундов",
    "Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und bleiben im normalen Aufnahmeordner.":
        "Этот диск отформатирован в FAT32. Раунды от 4 ГБ на него не помещаются и остаются в обычной папке записей.",
    "Ordner für Farming-Runden gewählt.":
        "Папка для фарм-раундов выбрана.",
    "Farming-Runden kommen wieder in den Unterordner.":
        "Фарм-раунды снова попадают в подпапку.",
    "Nicht zwischen den normalen Runden.":
        "Не среди обычных раундов.",
    "Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "Фарм-раунды снова попадают в подпапку «Farming» папки записей. То, что лежит в отдельной папке, остаётся там и в списке.",
    # FSC-0133: a folder of their own for clips
    "Clip-Laufwerk nicht angeschlossen.":
        "Диск для клипов не подключён.",
    "Warte auf das Clip-Laufwerk …":
        "Ожидание диска для клипов …",
    "Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.":
        "Диск для клипов не подключён. {file} теперь лежит в обычной папке записей, в «Clips».",
    "Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.":
        "Диск для клипов не подключён. Теперь они лежат в обычной папке записей, в «Clips».",
    "das Fenster wurde vorher geschlossen":
        "окно было закрыто раньше",
    "Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Диск для клипов не подключён — мгновенные клипы пока остаются в обычной папке записей и будут перемещены позже.",
    "{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.":
        "Не удалось переместить {file} в папку для клипов, файл остаётся в обычной папке записей.",
    "Ordner für Clips":
        "Папка для клипов",
    "Im Aufnahmeordner unter „Clips“.":
        "В папке записей, в «Clips».",
    "Ordner für Clips wählen …":
        "Выбрать папку для клипов …",
    "Zurück zum Aufnahmeordner":
        "Вернуть папку записей",
    "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen neue Clips in den Aufnahmeordner.":
        "Новые клипы, монтажи и стоп-кадры попадают в эту папку, в подпапку «Clips», в том числе на другом диске. Мгновенные клипы (F8) переносятся после раунда. Прежние клипы остаются на месте и в списке. Если диска нет, новые клипы попадают в папку записей.",
    "Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "Клипы снова попадают в подпапку «Clips» папки записей. То, что лежит в отдельной папке, остаётся там и в списке.",
    "Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.":
        "Это пересекается с папкой для клипов: её видео попали бы в список дважды или неверно. Выберите другую папку.",
    "Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. Wähle einen anderen Ordner.":
        "Папка пересекается с папкой записей или с папкой для фарм-раундов. Выберите другую папку.",
    "Ordner für Clips gewählt.":
        "Папка для клипов выбрана.",
    "Clips kommen wieder in den Aufnahmeordner.":
        "Клипы снова попадают в папку записей.",
    # a video cut off on its way is named as what it is
    "das Video ist unvollständig, es endet früher, als die Datei angibt":
        "видео неполное: оно заканчивается раньше, чем указано в файле",
    # FSC-0100: a trial recording in which nothing of the game was heard
    "Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“.":
        "Готово. OBS записывает, но звука игры в пробной записи не слышно. Возможно, DBD в этот момент молчал, например в фоне. Если звука нет и в ваших записях, проверьте его в «Подключения → OBS».",
    'Aufnahmen löschen ({n})': 'Удалить записи ({n})',
    'Clips löschen ({n})': 'Удалить клипы ({n})',
    'Diese {n} Dateien von der Platte löschen?': 'Удалить эти файлы с диска ({n})?',
    'Löscht alles Markierte von der Platte – nach Rückfrage.': 'Удаляет с диска всё отмеченное – после вопроса.',
    # FSC-0081: "Minimal / Alles" in the window
    "Umfang":
        "Набор функций",
    "Minimal":
        "Минимум",
    "„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout dabei nicht aus dem Bild.":
        "«Минимум» показывает в игре только карту, её название и время раунда, а по желанию и снаряжение. Раунды по-прежнему считаются, настроенные данные матчей по-прежнему загружаются. Очки и результат с экрана не считываются.",
    "die Datei ist noch in einem Programm geöffnet":
        "файл ещё открыт в какой-то программе",
    "verdeckt nichts":
        "ничего не скрывает",
    "Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. Deine Daten bleiben.":
        "Скрыты: статистика, записи, калькулятор, 1v1, таймеры и остальные части оверлея. «Сервер» остаётся, только если вы выбрали регионы. Ваши данные сохраняются.",
    "Umstellen unter Einstellungen → Allgemein → Umfang.":
        "Переключить: Настройки → Общие → Набор функций.",
    "Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.":
        "Переключить можно в любой момент: вверху страницы «Обзор» или в разделе Настройки → Общие → Набор функций.",
    "„{page}“ gibt es nur bei „Alles“.":
        "«{page}» есть только в режиме «Всё».",
    "Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.":
        "Переключится, как только закончатся раунд и запись.",
    "Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.":
        "Не удалось переключить набор функций. Всё остаётся как было.",
    "Karte zeigen":
        "Показывать карту",
    "Rundenzeit zeigen":
        "Показывать время раунда",
    "Status und aktuelle Map auf einen Blick":
        "Состояние и текущая карта с первого взгляда",
    "{place}, Grösse {size} %, Deckkraft {opacity} %":
        "{place}, размер {size} %, непрозрачность {opacity} %",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.":
        "Ваша заметка к этой карте – сохраняется при вводе. Пусто = нет заметки.",
    "Gilt für alle Maps.":
        "Действует для всех карт.",
    "Nur bei „Alles“":
        "Только в режиме «Всё»",
    "Wie viel soll Fog Scout zeigen?":
        "Сколько должен показывать Fog Scout?",
    "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.":
        "Только карта, её название и время раунда. Снаряжение можно включить дополнительно.",
    "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.":
        "А также статистика, записи, калькулятор, таймеры, 1v1, сервер и больше в игре.",
    "Ohne Auswahl bleibt es bei „Alles“.":
        "Без выбора остаётся «Всё».",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.":
        "Fog Scout может запускаться вместе с Windows и тихо ждать в области уведомлений (рядом с часами), пока не запустится DBD.",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}":
        "Через «Справку» слева внизу это знакомство можно начать заново в любой момент. Там же есть руководство. {pages}",
    "Namen verdecken":
        "Скрыть имена",
    "Nur eine Tonspur nehmen":
        "Оставить одну звуковую дорожку",
    "In die Playlist":
        "Добавить в плейлист",
    "ist auf YouTube":
        "уже на YouTube",
    "fertig":
        "готово",
    "Speicherorte":
        "Места сохранения",
    "Jeder Ordner kann auf einer anderen Festplatte liegen.":
        "Каждая папка может быть на своём диске.",
    "Im Unterordner „Farming“, wenn du sie unten getrennt ablegst.":
        "В подпапке «Farming», если ниже включено отдельное хранение.",
    "Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.":
        "Это уже обычное место: {path}\n\nЧтобы сохранять в другом месте, выберите папку вне папки записей.",
    "Eigenes Dateifenster":
        "Собственное окно файлов",
    "Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht.":
        "Нужно, только если окно Windows для сохранения или выбора работает с ошибками.",
    "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner wählst. Mit Administratorrechten nimmt es immer das eigene.":
        "Fog Scout открывает своё окно вместо окна Windows, когда вы сохраняете файл или выбираете папку. С правами администратора всегда открывается своё.",
}
