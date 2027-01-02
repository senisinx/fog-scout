"""Korean texts (1.47): the German text of the code is the key, as in i18n_en.EN – a text missing here
shows in English (i18n.table). Made from the English texts; tests/test_i18n.py checks keys and placeholders."""
T = {
    'Alle Regionen dieses Kontinents auswählen oder abwählen': '이 대륙의 모든 지역 선택 또는 선택 해제',
    'wird erlaubt': '허용 예정',
    'wird gesperrt': '차단 예정',
    'erlaubt': '허용됨',
    'Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\nKurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden.':
        'Fog Scout가 이미 실행 중이지만 응답하지 않습니다(또는 종료하는 중입니다).\n\n잠시 기다린 후 다시 시작하세요. 그래도 안 되면 작업 관리자의 ‘세부 정보’에서 ‘{exe}’(Fog Scout)를 종료하세요.',
    'Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\nIm Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu starten.':
        'Fog Scout를 다시 시작할 수 없습니다: 이전 프로그램이 아직 백그라운드에서 실행 중입니다.\n\n작업 관리자의 ‘세부 정보’에서 ‘{exe}’(Fog Scout)를 종료하고 프로그램을 다시 시작하세요.',
    'Start fehlgeschlagen:':
        '시작 실패:',
    'Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt unverändert.':
        '지금까지 Fog Scout를 start.bat으로 사용했습니다:\n{folder}\n\n설정, 라운드, 매치 데이터, 백업, 직접 추가한 맵 이미지를 설치된 버전으로 가져올까요? 이전 폴더는 그대로 유지됩니다.',
    'Übernahme fehlgeschlagen: {error}':
        '가져오기 실패: {error}',
    'Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv.':
        'Windows가 아닙니다: 창 검색, 단축키, 클릭 통과는 Windows에서만 작동합니다.',
    'Bereit. {n} Maps geladen, Spielsprachen: {langs}.':
        '준비 완료. 맵 {n}개 로드됨, 게임 언어: {langs}.',
    'Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik im Spiel sind ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite Overlay.':
        '화면 {w}×{h}에 게임 화면 옆 검은 여백이 없습니다: 게임 내 시스템 값, ‘오늘’, 음악이 꺼졌습니다(게임 화면 위에 표시되기 때문). 오버레이 페이지에서 켤 수 있습니다.',
    'Automatisch (Windows-Sprache)':
        '자동(Windows 언어)',
    'Erkennung':
        '인식',
    'Overlay':
        '오버레이',
    'System':
        '시스템',
    'Fehler':
        '오류',
    'automatisch':
        '자동',
    'oben links':
        '왼쪽 위',
    'oben rechts':
        '오른쪽 위',
    'unten links':
        '왼쪽 아래',
    'unten rechts':
        '오른쪽 아래',
    'eigene Position':
        '사용자 지정 위치',
    'Karte ein/aus':
        '맵 켜기/끄기',
    'Layout-Variante':
        '레이아웃 변형',
    'Bildschirm scannen':
        '화면 스캔',
    'Vorherige Map':
        '이전 맵',
    'Nächste Map':
        '다음 맵',
    'Grösser':
        '크게',
    'Kleiner':
        '작게',
    'Mit Maus verschieben':
        '마우스로 이동',
    'Noch keine Map':
        '아직 맵 없음',
    'Karte ausblenden':
        '맵 숨기기',
    'Karte einblenden':
        '맵 표시',
    'Scannen':
        '스캔',
    'Overlay testen':
        '오버레이 테스트',
    'Test beenden':
        '테스트 종료',
    'Bild hinzufügen …':
        '이미지 추가 …',
    'Zuordnen …':
        '지정 …',
    'Server':
        '서버',
    'Einstellungen':
        '설정',
    'Layout {n} von {total}':
        '레이아웃 {n}/{total}',
    '(unsicher)':
        '(불확실)',
    'manuell gewählt':
        '직접 선택함',
    'per Scan gefunden':
        '스캔으로 찾음',
    'Letzte Runde: {time}':
        '마지막 라운드: {time}',
    'Unbekannte Map gelesen: „{text}“':
        '알 수 없는 맵 이름을 읽음: ‘{text}’',
    'Im Menü – Karte pausiert ({map})':
        '메뉴 화면 – 맵 일시 중지({map})',
    'Runde vorbei – wartet auf das nächste Match':
        '라운드 종료 – 다음 매치를 기다리는 중',
    'Karte ausgeblendet ({map})':
        '맵 숨겨짐({map})',
    'Wartet auf DBD':
        'DBD를 기다리는 중',
    'DBD läuft – automatische Erkennung ist aus (Map von Hand wählen)':
        'DBD 실행 중 – 자동 인식이 꺼져 있습니다(맵을 직접 선택하세요)',
    'Wartet auf das nächste Match':
        '다음 매치를 기다리는 중',
    'Simulation – wartet auf das Map-Banner':
        '시뮬레이션 – 맵 배너를 기다리는 중',
    'Im Match: {map}':
        '매치 중: {map}',
    'Karte eingeblendet':
        '맵 표시됨',
    'Kartenbild hinzufügen …':
        '맵 이미지 추가 …',
    'eigenes Bild für eine Map (Hintergrund wird entfernt)':
        '맵에 쓸 직접 만든 이미지(배경이 제거됨)',
    'Eigene Bilder':
        '내 이미지',
    'Position':
        '위치',
    'Zurücksetzen':
        '초기화',
    'Horizontal':
        '가로',
    'Vertikal':
        '세로',
    'Fertig':
        '완료',
    '0 % = links/oben, 100 % = rechts/unten':
        '0% = 왼쪽/위, 100% = 오른쪽/아래',
    'Karte im schwarzen Rand halten':
        '맵을 검은 여백 안에 유지',
    'Darstellung':
        '모양',
    'Grösse':
        '크기',
    'Karte im Overlay eingeblendet.':
        '오버레이에 맵이 표시됩니다.',
    'Karte im Overlay aus – es werden nur Timer, Ort und Ping angezeigt.':
        '오버레이의 맵 꺼짐 – 타이머, 위치, 핑만 표시됩니다.',
    'nichts anzuzeigen':
        '표시할 내용 없음',
    'Für diese Map zurücksetzen':
        '이 맵 초기화',
    'eigene Grösse {n} % (Hotkeys/Strg+Mausrad)':
        '개별 크기 {n}%(단축키/Ctrl+휠)',
    'gedreht um {deg}°':
        '{deg}° 회전됨',
    'Killer':
        '살인마',
    'Survivor':
        '생존자',
    'Rolle':
        '역할',
    'Rolle: {role}':
        '역할: {role}',
    'Alle Rollen':
        '모든 역할',
    'Custom Game':
        '사용자 지정 게임',
    'Custom Games':
        '사용자 지정 게임',
    'Farming':
        '파밍',
    'Stil':
        '스타일',
    'Original':
        '원본',
    'Dunkel':
        '어둡게',
    'Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.':
        '보라색 바닥의 원래 맵 그대로 – 게임 안에서도 적용됩니다.',
    'Klassisch':
        '클래식',
    'Glas-Karten':
        '유리 카드',
    'Chips & Icons':
        '칩 & 아이콘',
    'Minimal Line':
        '미니멀 라인',
    'SYSTEM':
        '시스템',
    'Farming an/aus':
        '파밍 켜기/끄기',
    'Farming-Runden':
        '파밍 라운드',
    'Runden ohne Crossplay als Farming zählen':
        '크로스플레이 없는 라운드를 파밍으로 집계',
    'Alle Runden auf':
        '모든 라운드 켜짐',
    'Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter „Letzte Runden“.':
        '파밍 라운드도 통계에 포함되며 ‘파밍 숨기기’로 제외할 수 있습니다. 크로스플레이가 꺼져 있거나 선택한 지역이면 파밍으로 봅니다. 개별 라운드는 ‘최근 라운드’에서 바꿉니다.',
    '{map} ({when}) zählt jetzt als Farming-Runde.':
        '{map}({when})은(는) 이제 파밍 라운드로 집계됩니다.',
    '{map} ({when}) zählt wieder als normale Runde.':
        '{map}({when})은(는) 다시 일반 라운드로 집계됩니다.',
    'Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.':
        '참고: {region}의 라운드는 설정에 따라 계속 파밍으로 집계됩니다.',
    'Crossplay war aus – die Runde zählt als Farming-Runde.':
        '크로스플레이가 꺼져 있었습니다 – 이 라운드는 파밍 라운드로 집계됩니다.',
    'Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt.':
        '크로스플레이가 꺼져 있었고 로비가 사용자 지정 게임처럼 보였습니다 – 통계 페이지에 공개 매치로 표시되면 이 라운드는 파밍 라운드로 집계됩니다.',
    '{off} von {n} Blicken mit Kreuz':
        '{n}번 중 {off}번 X 표시 확인',
    'letzter Blick':
        '마지막 확인',
    'Crossplay ist aus ({looks}) – die nächste Runde zählt als Farming-Runde.':
        '크로스플레이 꺼짐({looks}) – 다음 라운드는 파밍 라운드로 집계됩니다.',
    'Crossplay ist an ({looks}) – keine Farming-Runde.':
        '크로스플레이 켜짐({looks}) – 파밍 라운드 아님.',
    'Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ mit „Farming an/aus“ korrigierbar).':
        '사용자 지정 게임으로 인식됨 – 이 라운드는 파밍으로 집계되지 않습니다(‘최근 라운드’에서 ‘파밍 켜기/끄기’로 수정하세요).',
    'Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.':
        '이 라운드의 로비 없음({why}) – 파밍으로 집계되지 않습니다.',
    'Lobby zu alt':
        '로비가 너무 오래됨',
    'Lobby nicht gesehen':
        '로비를 보지 못함',
    'Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden zählen überall mit, bis „Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie immer. Runden auf der Farming-Region (Einstellungen → Match-Daten) bleiben Farming.':
        '이 라운드를 파밍 라운드 또는 다시 일반 라운드로 집계합니다. 파밍 라운드는 ‘파밍 숨기기’로 제외하기 전까지 어디에서나 집계되며, ‘파밍’ 탭에는 항상 표시됩니다. 파밍 지역(설정 → 매치 데이터)의 라운드는 계속 파밍으로 남습니다.',
    'Farming ausblenden':
        '파밍 숨기기',
    'An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, Aufnahmen und Clips draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere Runde. Der Reiter Statistik → Farming zeigt sie immer.':
        '켜기: 파밍 라운드(크로스플레이 꺼짐, 파밍 지역, 파밍 파트너)를 통계, 녹화, 클립에서 제외합니다 – 세 가지 모두에 적용되는 하나의 스위치입니다. 끄기: 다른 라운드처럼 집계됩니다. 통계 → 파밍 탭에는 항상 표시됩니다.',
    'Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), zählt die nächste Runde als Farming-Runde.':
        '로비에 빨간 X 표시가 있는 지구본(크로스플레이 꺼짐)이 보이면 다음 라운드는 파밍 라운드로 집계됩니다.',
    'Custom Game – keine Wartezeit.':
        '사용자 지정 게임 – 대기 시간 없음.',
    'Suche läuft: {time}':
        '검색 중: {time}',
    'Suche nach einem Match gestartet.':
        '매치 검색을 시작했습니다.',
    'Lobby verlassen – sie zählt für keine Runde.':
        '로비를 나갔습니다 – 어떤 라운드에도 집계되지 않습니다.',
    'Suche abgebrochen.':
        '검색이 취소되었습니다.',
    'Lobby gefunden nach {time}{role}.':
        '{time} 후 로비를 찾았습니다{role}.',
    'Lobby gefunden{role}.':
        '로비를 찾았습니다{role}.',
    'Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit.':
        '로비가 잠깐만 보였습니다 – 역할과 크로스플레이는 그대로 사용하고 대기 시간은 없습니다.',
    'Wartezeit {time}':
        '{time} 대기',
    '{n}× Aussetzer':
        '끊김 {n}회',
    'Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).':
        '매치 중 생존자 목록: {role}(으)로 플레이했습니다(로비에서 읽은 것과 다름).',
    'Ergebnisbildschirm (zweiter Blick): gespielt als {role}.':
        '결과 화면(두 번째 확인): {role}(으)로 플레이했습니다.',
    'Ergebnisbildschirm: gespielt als {role}.':
        '결과 화면: {role}(으)로 플레이했습니다.',
    'Wartezeit':
        '대기 시간',
    'Regionen':
        '지역',
    'Markierte Runde:':
        '선택한 라운드:',
    'Benachrichtigungen':
        '알림',
    'Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.':
        '{map} 라운드는 집계되지 않았습니다: 종료를 인식하지 못했습니다.',
    'Runde gespeichert, die vorher nicht geschrieben werden konnte.':
        '이전에 기록하지 못한 라운드를 저장했습니다.',
    'Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder ein grösseres Ziel wählen.':
        '{mb} MB에 비해 너무 깁니다: 최대 {limit}초까지 들어가며, 이 클립은 {seconds}초입니다 – 더 짧게 자르거나 더 큰 목표를 선택하세요.',
    'Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer schneiden oder ein grösseres Ziel wählen.':
        '두 번째 시도에서도 파일이 {mb} MB보다 커서 저장하지 않았습니다 – 더 짧게 자르거나 더 큰 목표를 선택하세요.',
    '⚠ zu lang für {mb} MB (höchstens {limit} s)':
        '⚠ {mb} MB에 비해 너무 깁니다 (최대 {limit}초)',
    'Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt vorher nach {folder}. Das Programm startet danach neu.':
        '모든 설정을 파일의 설정으로 바꿀까요? 맵·킬러별 메모, 즐겨찾기, 편집 템플릿도 바뀝니다. 먼저 현재 설정의 사본을 {folder}에 저장합니다. 그 후 프로그램이 다시 시작됩니다.',
    'Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).':
        '설정을 백업할 수 없습니다 – 아무것도 가져오지 않았습니다 ({error}).',
    'Einstellungen vor dem Import gesichert: {name}':
        '가져오기 전에 설정을 백업했습니다: {name}',
    'settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre Fog Scout neu starten.':
        'settings.json이 다른 프로그램에 의해 잠겨 있습니다 – 이 세션은 기본값으로 실행되며 아무것도 저장하지 않고, 파일은 그대로 유지됩니다. 잠금이 풀리면 Fog Scout를 다시 시작하세요.',
    'Einstellungen gesperrt':
        '설정이 잠김',
    'Ein Projektstand von {when} wurde beim Speichern unterbrochen und nicht geöffnet. Der Stand davor liegt in den Sicherungen.':
        '{when}의 프로젝트 상태 저장이 중단되어 열지 않았습니다. 그 이전 상태는 백업에 있습니다.',
    'Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt.':
        '그 사이에 프로젝트 파일이 생겼습니다 – 아무것도 복원하지 않았습니다.',
    'Einstellungen exportieren …':
        '설정 내보내기 …',
    'Einstellungen importieren …':
        '설정 가져오기 …',
    'Einstellungen exportieren':
        '설정 내보내기',
    'Einstellungen importieren':
        '설정 가져오기',
    'Export fehlgeschlagen: {error}':
        '내보내기 실패: {error}',
    'Einstellungen gesichert: {path}':
        '설정 저장됨: {path}',
    'Das ist keine Einstellungsdatei von Fog Scout ({error}).':
        'Fog Scout 설정 파일이 아닙니다({error}).',
    'Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.':
        '파일의 편집 템플릿을 확인할 수 없습니다 – 기존 템플릿을 유지합니다.',
    'Einstellungen importiert aus {path}.':
        '{path}에서 설정을 가져왔습니다.',
    'Bitte das Programm jetzt neu starten.':
        '지금 프로그램을 다시 시작하세요.',
    'Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, eigene Map-Zuordnungen, Overlay, Regionen … Die Statistik (rounds.jsonl) gehört nicht dazu.':
        '모든 설정을 파일에 저장합니다: 단축키, 맵별 크기와 회전, 직접 지정한 맵, 오버레이, 지역 … 통계(rounds.jsonl)는 포함되지 않습니다.',
    'Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende Werte (ältere Sicherung) bekommen ihren Standard.':
        '내보낸 설정 파일을 불러오고 프로그램을 다시 시작합니다. 없는 값(이전 백업)은 기본값이 됩니다.',
    'Ton und Meldung, wenn eine Lobby gefunden wurde':
        '로비를 찾으면 소리와 알림',
    'Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist':
        '로비 카운트다운이 끝나 가는데 아직 READY를 누르지 않았으면 알림',
    'Nur wenn DBD nicht das aktive Fenster ist':
        'DBD가 활성 창이 아닐 때만',
    'Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog Scout ein eigenes Fenster unten rechts – Windows blendet seine beim Spielen aus.':
        'Dead by Daylight가 실행 중이 아니면 Windows 알림으로 표시됩니다. 게임 중에는 Windows가 알림을 숨기므로 Fog Scout가 오른쪽 아래에 자체 창을 표시합니다.',
    'Meldung testen':
        '테스트 알림',
    'Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.':
        '알림을 표시하고 소리를 재생합니다 – 어디에 나타나는지 확인할 수 있습니다.',
    'Lobby gefunden':
        '로비를 찾았습니다',
    'nach {time}':
        '{time} 후',
    'READY drücken.':
        'READY를 누르세요.',
    'Lobby startet gleich':
        '곧 로비가 시작됩니다',
    'Noch {n} s – READY ist noch nicht gedrückt.':
        '{n}초 남음 – 아직 READY를 누르지 않았습니다.',
    'Lobby-Countdown läuft ab, READY ist noch nicht gedrückt.':
        '로비 카운트다운이 끝나 가는데 READY를 누르지 않았습니다.',
    'Ø Ping':
        '평균 핑',
    'Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, wenn du während der Suche etwas anderes machst.':
        'DBD가 로비를 찾는 즉시 소리를 재생하고 Windows 알림을 표시합니다 – 검색 중에 다른 일을 할 때 편리합니다.',
    'Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.':
        '로비 카운트다운이 15초 아래로 내려갔는데 READY를 누르지 않았으면 다시 알립니다.',
    'Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.':
        'DBD가 맨 앞에 있을 때는 알림 없음 – 직접 로비를 볼 수 있기 때문입니다.',
    'Bilanz der Sitzung zeigen, wenn DBD beendet wurde':
        'DBD를 닫으면 세션 기록 표시',
    'Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.':
        'DBD를 닫고 약 15초 후: 세션의 라운드 수, 플레이 시간, 그리고 매치 데이터가 있으면 평균 처치, 탈출, 블러드포인트를 알림으로 표시합니다. 로그에도 기록됩니다.',
    'Sitzung beendet':
        '세션 종료',
    '1 Runde':
        '1라운드',
    '{bp} BP':
        '{bp} BP',
    'Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)':
        '라운드에서 블러드포인트를 얻지 못하면 알림(한도 도달)',
    'Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe wie davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der Runde sind verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.':
        'Fog Scout는 로비 오른쪽 위의 블러드포인트 잔액을 읽습니다. 집계된 라운드 후에도 잔액이 이전과 같으면 한도에 도달한 것입니다(보통 500만, 기록서 보상 후에는 더 많음) – 그 라운드의 포인트는 사라집니다. 소리와 알림은 DBD가 맨 앞에 있을 때도 나옵니다. 사용자 지정 게임은 집계되지 않습니다.',
    'Blutpunkte unverändert: {bp} vor und nach der Runde – das Cap ist erreicht, die Punkte dieser Runde sind verfallen.':
        '블러드포인트 변화 없음: 라운드 전후 모두 {bp} – 한도에 도달해 이번 라운드의 포인트가 사라졌습니다.',
    'Blutpunkte-Cap erreicht':
        '블러드포인트 한도 도달',
    '{bp} BP vor und nach der Runde – im Blutnetz ausgeben, sonst bringt auch die nächste Runde nichts.':
        '라운드 전후 모두 {bp} BP – 블러드웹에서 사용하세요. 그렇지 않으면 다음 라운드에서도 얻지 못합니다.',
    'Blutpunkte: +{gain} in dieser Runde, Stand {bp}.':
        '블러드포인트: 이번 라운드 +{gain}, 잔액 {bp}.',
    'Blutpunkte: Stand {bp} nach der Runde, vorher {before}.':
        '블러드포인트: 라운드 후 잔액 {bp}, 이전 {before}.',
    'BP-Stand':
        'BP 잔액',
    'Aussetzer':
        '멈춤',
    'Alles sichern (ZIP) …':
        '모두 백업(ZIP) …',
    'Aus Sicherung wiederherstellen (ZIP) …':
        '백업에서 복원(ZIP) …',
    'Aus Sicherung wiederherstellen':
        '백업에서 복원',
    'Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. Die Einstellungen der Sicherung nur auf eigene Rückfrage.':
        '‘모두 백업’의 백업을 현재 데이터와 합칩니다: 없는 라운드, 매치 데이터, 맵 이미지, 배너가 추가되고 기존 데이터는 그대로 유지됩니다. 먼저 무엇이 추가될지 보여 줍니다. 백업의 설정은 별도로 묻습니다.',
    'Während einer Runde nicht möglich – nach dem Rundenende noch einmal.':
        '라운드 중에는 할 수 없습니다 – 라운드가 끝난 후 다시 시도하세요.',
    'Das ist keine Sicherung von Fog Scout ({error}).':
        'Fog Scout 백업이 아닙니다({error}).',
    '{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner':
        '라운드 {rounds}개, 집계되지 않은 라운드 {lost}개, 매치 {matches}개, 이미지/배너 {files}개',
    'fehlende Angaben zu {n} Matches':
        '매치 {n}개의 누락된 데이터',
    'Alles aus der Sicherung ist schon da – nichts hinzuzufügen.':
        '백업의 모든 항목이 이미 있습니다 – 추가할 것이 없습니다.',
    'Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher kommt eine Kopie der Runden und Match-Daten nach backup/.':
        '백업에서 추가: {what}. 이미 있음(그대로 유지): {known}. 먼저 라운드와 매치 데이터의 사본이 backup/에 저장됩니다.',
    'Zusammenführen':
        '합치기',
    'Wiederherstellen fehlgeschlagen: {error}':
        '복원 실패: {error}',
    'Aus der Sicherung hinzugefügt: {what}.':
        '백업에서 추가됨: {what}.',
    'Einstellungen der Sicherung nicht lesbar: {error}':
        '백업의 설정을 읽을 수 없습니다: {error}',
    'Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen.':
        '백업에 설정도 들어 있습니다 – 가져오면 현재 설정이 바뀝니다.',
    'Installation prüfen':
        '설치 확인',
    'Prüft, ob alle Teile des Programms da sind und laufen.':
        '프로그램의 모든 부분이 있고 작동하는지 확인합니다.',
    'Alles in Ordnung – {n} Prüfungen bestanden.':
        '이상 없음 – 검사 {n}개 통과.',
    'Fehler gefunden – Einzelheiten im Log.':
        '오류 발견 – 자세한 내용은 로그에 있습니다.',
    'Keine weiteren Einzelheiten.':
        '추가 세부 정보가 없습니다.',
    '{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.':
        '통계 페이지에 결과가 없는 항목 {n}개 – 집계하지 않습니다.',
    'Installation wird geprüft …':
        '설치를 확인하는 중 …',
    'Installation prüfen – Fehler: {line}':
        '설치 확인 – 실패: {line}',
    '{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup erneut ausführen) behebt fehlende Dateien meist.':
        '검사 {total}개 중 {n}개 실패 – 자세한 내용은 로그에 있습니다. 다시 설치하면(설치 프로그램 재실행) 보통 누락된 파일이 복구됩니다.',
    'Alle {n} Prüfungen bestanden: {names}.':
        '검사 {n}개 모두 통과: {names}.',
    'Installation prüfen: {text}':
        '설치 확인: {text}',
    'Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, Telemetrie aus, Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft als eigener Prozess, Ergebnis im Log.':
        '모든 것이 있고 작동하는지 확인합니다: 프로그램 파일, 맵 이미지, 라이브러리, 모든 모듈, 텔레메트리 꺼짐, 텍스트 인식, ffmpeg, Qt – 모든 빌드에서 하는 것과 같은 자체 검사입니다. 별도 프로세스로 실행되며 결과는 로그에 기록됩니다.',
    'Alles sichern':
        '모두 백업',
    'Gesichert: {n} Dateien in {path}':
        '백업됨: 파일 {n}개 → {path}',
    'Sichern fehlgeschlagen: {error}':
        '백업 실패: {error}',
    'Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), eigene Kartenbilder und den Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für einen anderen PC. Aufnahmen und Logs bleiben draussen.':
        '라운드, 매치 데이터, 설정(비밀번호와 이 PC 고유 값 제외), 직접 추가한 맵 이미지, 배너 모음을 하나의 ZIP 파일에 담습니다 – 보관하거나 다른 PC에서 쓸 수 있습니다. 녹화와 로그는 포함되지 않습니다.',
    'Spielmodus':
        '게임 모드',
    'Eigener Charakter':
        '내 캐릭터',
    'Herkunft':
        '출처',
    'nur Match-Daten':
        '매치 데이터만',
    'Eigene Perks':
        '내 퍼크',
    'JSON (für eigene Auswertungen)':
        'JSON(직접 분석용)',
    'Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für eigene Auswertungen (Python, Tabellen, jq).':
        '라운드마다 객체 하나, 열 제목을 키로 하는 목록 – 직접 분석할 때 사용합니다(Python, 스프레드시트, jq).',
    'Rolle für {map} ({when}) auf {role} geändert.':
        '{map}({when})의 역할이 {role}(으)로 바뀌었습니다.',
    'Rolle konnte nicht gespeichert werden: {error}':
        '역할을 저장할 수 없습니다: {error}',
    'Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).':
        '이 라운드를 살인마 라운드로 집계합니다(인식이 틀렸을 때).',
    'Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).':
        '이 라운드를 생존자 라운드로 집계합니다(인식이 틀렸을 때).',
    'Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.':
        '이 라운드를 사용자 지정 게임으로 집계합니다 – 대기 시간에서 제외됩니다.',
    'Noch keine Wartezeiten in dieser Auswahl.':
        '이 선택에는 아직 대기 시간이 없습니다.',
    'nach Wochentag':
        '요일별',
    'nach Uhrzeit':
        '시간대별',
    'nach Region':
        '지역별',
    'Wann/Wo':
        '언제/어디서',
    'Ø Wartezeit':
        '평균 대기',
    'Kürzeste':
        '최단',
    'Warten':
        '대기',
    'Uhr':
        '시간',
    'Montag':
        '월요일',
    'Dienstag':
        '화요일',
    'Mittwoch':
        '수요일',
    'Donnerstag':
        '목요일',
    'Freitag':
        '금요일',
    'Samstag':
        '토요일',
    'Sonntag':
        '일요일',
    'Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm die Suche gesehen hat. Custom Games haben keine Wartezeit.':
        '‘CANCEL’(검색 중)부터 로비를 찾을 때까지 측정합니다 – 프로그램이 검색을 본 경우에만. 사용자 지정 게임에는 대기 시간이 없습니다.',
    'Map-Namen oben einfügen (wie bei den mitgelieferten Karten)':
        '맵 이름을 위에 표시(기본 제공 맵처럼)',
    'Das Bild hat oben schon einen Namen – es wird keiner hinzugefügt.':
        '이미지 위에 이미 이름이 있습니다 – 추가하지 않습니다.',
    'Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.':
        '기본 제공 맵 스타일로 맵 위에 그림자가 있는 흰색 맵 이름을 씁니다. 이미지 위에 이미 이름이 있으면 아무것도 하지 않습니다. 맵을 회전해도 이름은 똑바로 유지됩니다.',
    'Drehen':
        '회전',
    'Karte drehen':
        '맵 회전',
    'Etage wechseln':
        '층 전환',
    'Beide Etagen':
        '두 층 모두',
    'Etage {n} von {total}':
        '{n}/{total}층',
    'Diese Map hat nur eine Etage.':
        '이 맵은 층이 하나뿐입니다.',
    'Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → unten → oben → beide. Gilt bis zur nächsten Map.':
        '층이 있는 맵(Midwich)의 표시를 전환합니다: 두 층을 위아래로 → 아래층 → 위층 → 두 층. 다음 맵까지 유지됩니다.',
    'Etagen untereinander zeigen':
        '층을 위아래로 표시',
    'An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ oder der Hotkey schaltet jederzeit um.':
        '켜기: 층이 있는 맵(Midwich)의 모든 층을 위아래로, 위층을 아래층 위에 표시합니다 – 공간이 허락하는 한 각각 일반 맵 크기로. 끄기: 아래층부터 시작합니다. ‘층’ 버튼이나 단축키로 언제든 전환할 수 있습니다.',
    '{map} um {deg}° gedreht.':
        '{map}이(가) {deg}° 회전되었습니다.',
    'Drehung für {map} entfernt.':
        '{map}의 회전이 제거되었습니다.',
    'Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name darüber bleibt aufrecht, die Zahlen in der Karte drehen sich mit.':
        '표시 중인 맵을 시계 방향으로 90° 회전합니다(맵마다 기억됨). 위의 맵 이름은 똑바로 유지되고 맵 안의 숫자는 함께 회전합니다.',
    'Eigene Grösse für {map} entfernt – es gilt wieder der Schieberegler.':
        '{map}의 개별 크기가 제거되었습니다 – 슬라이더가 다시 적용됩니다.',
    'Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder der Schieberegler für alle Maps.':
        '표시 중인 맵의 개별 크기와 회전을 제거합니다 – 모든 맵에 대한 슬라이더가 다시 적용됩니다.',
    'Deckkraft':
        '불투명도',
    'Nur zeigen, wenn DBD das aktive Fenster ist':
        'DBD가 활성 창일 때만 표시',
    'Map-Namen über der Karte anzeigen':
        '맵 위에 맵 이름 표시',
    'Rundentimer unter der Karte anzeigen':
        '맵 아래에 라운드 타이머 표시',
    'Transparenter Rand um die Karte':
        '맵 주위에 투명한 테두리',
    'Map beim Match-Start automatisch erkennen':
        '매치가 시작되면 맵을 자동으로 인식',
    'Overlay ausblenden, sobald ich nicht mehr in der Runde bin':
        '라운드에서 나가면 바로 오버레이 숨기기',
    'erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD':
        '결과 화면, 로비/메뉴, 로딩 화면, DBD 종료를 인식합니다',
    'Overlay pausieren, solange ein DBD-Menü offen ist':
        'DBD 메뉴가 열려 있는 동안 오버레이 일시 중지',
    'erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)':
        '보이는 마우스 포인터로 인식합니다(ESC 메뉴, 결과 화면, 로비)',
    'Spielsprache (Map-Namen)':
        '게임 언어(맵 이름)',
    'Erweitert':
        '고급',
    'Erweitert (Fehlersuche)':
        '고급(문제 해결)',
    'Technik':
        '기술 정보',
    'Punkte der Score Events oben rechts zählen': '오른쪽 위 점수 이벤트의 점수 세기',
    'im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde': '매치 중 모서리를 초당 최대 4번 확인하며, 카테고리별 점수는 라운드에 저장됩니다',
    'Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.': '매치 중 오른쪽 위의 점수 이벤트(이름, 점수, 아이콘으로 본 카테고리, 링이 채워진 정도)를 읽고 각각 한 번씩 셉니다 – 카테고리별 점수는 이후 라운드에 저장됩니다.',
    'Punkte dieser Runde (gezählt, oben rechts): {points}': '이번 라운드 점수(오른쪽 위에서 집계): {points}',
    'Auch erkennen, wenn andere Fenster über DBD liegen':
        '다른 창이 DBD를 가려도 인식',
    'Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist':
        'OBS처럼 창 캡처 – DBD가 백그라운드에 있을 때만',
    'Scans/Sek.':
        '스캔/초',
    'Rundenende-Erkennung: {state}':
        '라운드 종료 인식: {state}',
    'Debug-Bilder speichern':
        '디버그 이미지 저장',
    'Banner jeder Erkennung für „Erkennung prüfen“ sammeln':
        '‘인식 확인’을 위해 인식할 때마다 배너 보관',
    '{n} Banner gesammelt':
        '배너 {n}개 보관됨',
    '1 Banner gesammelt':
        '배너 1개 보관됨',
    'letzte Prüfung: {hits} von {total} erkannt':
        '마지막 확인: {total}개 중 {hits}개 인식',
    'Erkennung prüfen':
        '인식 확인',
    'Korpus exportieren …':
        '모음 내보내기 …',
    'Korpus exportieren':
        '모음 내보내기',
    'Korpus-Ordner öffnen':
        '모음 폴더 열기',
    'Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map.':
        '아직 보관된 배너가 없습니다 – 맵을 인식할 때마다 추가됩니다.',
    'Erkennung prüfen: {n} Banner werden neu gelesen …':
        '인식 확인: 배너 {n}개를 다시 읽는 중 …',
    'Erkennung prüfen fehlgeschlagen: {error}':
        '인식 확인 실패: {error}',
    '{hits} von {total} Bannern wieder erkannt ({seconds} s).':
        '배너 {total}개 중 {hits}개를 다시 인식했습니다({seconds}초).',
    '{n} nicht lesbar.':
        '{n}개 읽을 수 없음.',
    'Erkennung prüfen: {text}':
        '인식 확인: {text}',
    'Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}':
        '인식 확인 – {stamp}: 예상 {want}, 읽음 ‘{read}’ → {got}',
    'Die Treffer, die fehlen, stehen im Log.':
        '놓친 배너는 로그에 있습니다.',
    'Korpus exportiert: {n} Dateien nach {path}':
        '모음 내보냄: 파일 {n}개 → {path}',
    'Korpus exportieren fehlgeschlagen: {error}':
        '모음 내보내기 실패: {error}',
    'Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen zeigen; er bleibt auf diesem PC.':
        '인식한 맵마다 배너 선 주변 부분(이름과 렐름)을 데이터 폴더의 corpus/에 최대 300개까지 보관합니다 – ‘인식 확인’의 기반입니다. 이 부분에는 플레이어 이름이 있는 왼쪽 HUD 가장자리가 보일 수 있으며, 이 PC에만 남습니다.',
    'Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.':
        '보관된 모든 배너를 인식 기능으로 다시 읽고 저장된 맵이 다시 나오는 수를 셉니다 – 업데이트 후나 게임 언어를 바꾼 후에 사용합니다. 백그라운드에서 실행되며 결과는 로그에 기록됩니다.',
    'Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.':
        '보관된 모든 배너와 세부 정보를 ZIP 파일에 담습니다 – 예를 들어 프로젝트 테스트에 제공할 때. 먼저 이미지를 확인하세요: 플레이어 이름이 보일 수 있습니다.',
    'Öffnet den Ordner corpus/ im Datenordner.':
        '데이터 폴더의 corpus/ 폴더를 엽니다.',
    'Bildschirm jetzt scannen':
        '지금 화면 스캔',
    'Diagnose kopieren':
        '진단 정보 복사',
    'Serverregionen':
        '서버 지역',
    'Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie anwendest und DBD neu startest.':
        '체크: DBD가 지금 찾는 곳. 자물쇠: 차단됨. 테두리: 내 선택. 적용하고 DBD를 다시 시작하면 반영됩니다.',
    'Region':
        '지역',
    'Ping messen':
        '핑 측정',
    'Auswahl anwenden':
        '선택 적용',
    'Alles freigeben':
        '모두 허용',
    'Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder erlaubt noch verboten – du entscheidest selbst.':
        'VPN을 쓰면 다른 곳으로 연결될 수 있습니다. BHVR은 이런 프로그램을 허용하지도 금지하지도 않았습니다 – 결정은 본인 몫입니다.',
    'Warte auf Windows (Administratorrechte) …':
        'Windows(관리자 권한)를 기다리는 중 …',
    'Aus':
        '끄기',
    'DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.':
        'DBD가 1920×1080보다 작은 {w}×{h}로 실행 중입니다: 로비 버튼과 살인마 이름을 읽는 정확도가 떨어지며, 맵은 거의 영향이 없습니다. 가능하면 창을 키우세요.',
    'DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.':
        'DBD 창이 16:9보다 좁습니다({w}×{h}): 이 비율은 테스트되지 않아 맵 및 라운드 종료 인식이 틀릴 수 있습니다. 가장 안전한 것은 16:9 이상입니다.',
    'hosts-Datei nicht lesbar: {error}':
        'hosts 파일을 읽을 수 없습니다: {error}',
    'DBD sucht zurzeit nur hier: {regions}.':
        'DBD가 지금 여기서만 찾습니다: {regions}.',
    'DBD sucht zurzeit überall ausser hier: {regions}.':
        'DBD가 지금 다음을 제외한 모든 곳에서 찾습니다: {regions}.',
    '(keine)':
        '(없음)',
    'Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.':
        '직접 선택한 것은 없지만 다른 항목이 지역을 차단하고 있습니다.',
    'Keine Region gesperrt – DBD wählt selbst.':
        '차단된 지역 없음 – DBD가 직접 선택합니다.',
    'anderen Programmen':
        '다른 프로그램',
    ' Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).':
        ' DBD 서버에 대한 {who}의 항목이 {n}개 있습니다(적용 시 교체됨).',
    'Serverregionen: {text}':
        '서버 지역: {text}',
    'Messe Ping zu den Serverregionen …':
        '서버 지역까지 핑을 측정하는 중 …',
    'Ping fehlgeschlagen: {error}':
        '핑 측정 실패: {error}',
    'Keine Region hat geantwortet (Internet/Firewall/VPN?).':
        '응답한 지역이 없습니다(인터넷/방화벽/VPN?).',
    'Bitte mindestens eine Region auswählen.':
        '지역을 하나 이상 선택하세요.',
    '{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server werden dabei entfernt.':
        'DBD 서버에 대한 다른 프로그램(예: Make Your Choice)의 기존 항목 {n}개가 제거됩니다.',
    'Danach DBD neu starten, damit es wirkt.':
        '적용하려면 그 후 DBD를 다시 시작하세요.',
    'Serverregionen anwenden':
        '서버 지역 적용',
    'Nur noch {names} erlaubt':
        '{names}만 허용',
    'Es ist nichts gesperrt.':
        '차단된 것이 없습니다.',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?':
        'hosts 파일에서 DBD 서버 지역 차단을 모두 제거할까요(Make Your Choice의 차단 포함)?',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?':
        'hosts 파일에서 DBD 서버 지역 차단을 모두 제거할까요?',
    'Serverregionen freigeben':
        '서버 지역 허용',
    'Alle Regionen freigegeben':
        '모든 지역 허용됨',
    'Serverregionen: {text}. DBD neu starten, damit es wirkt.':
        '서버 지역: {text}. 적용하려면 DBD를 다시 시작하세요.',
    'Übernommen. DBD jetzt neu starten.':
        '적용되었습니다. 지금 DBD를 다시 시작하세요.',
    'Keine Änderung nötig.':
        '변경할 필요가 없습니다.',
    'unbekannter Fehler':
        '알 수 없는 오류',
    'Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren Regionen unabhängig von der hosts-Datei. In Make Your Choice „Revert to Default“ drücken.':
        'Make Your Choice의 방화벽 규칙(‘Enforced’)을 찾았습니다 – hosts 파일과 관계없이 지역을 차단합니다. Make Your Choice에서 ‘Revert to Default’를 누르세요.',
    'Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).':
        '주의: Make Your Choice의 방화벽 규칙이 활성 상태입니다(로그 참조).',
    'Europa':
        '유럽',
    'Amerika':
        '아메리카',
    'Asien':
        '아시아',
    'Ozeanien':
        '오세아니아',
    'frei':
        '허용됨',
    'gesperrt':
        '차단됨',
    'gesperrt (fremd)':
        '차단됨(다른 프로그램)',
    'umgeleitet (fremd)':
        '리디렉션됨(다른 프로그램)',
    'Frankfurt':
        '프랑크푸르트',
    'Irland':
        '아일랜드',
    'London':
        '런던',
    'USA Ost (N. Virginia)':
        '미국 동부(버지니아 북부)',
    'USA Ost (Ohio)':
        '미국 동부(오하이오)',
    'USA West (N. Kalifornien)':
        '미국 서부(캘리포니아 북부)',
    'USA West (Oregon)':
        '미국 서부(오리건)',
    'Kanada (Zentral)':
        '캐나다(중부)',
    'Südamerika (São Paulo)':
        '남아메리카(상파울루)',
    'Tokio':
        '도쿄',
    'Seoul':
        '서울',
    'Mumbai':
        '뭄바이',
    'Singapur':
        '싱가포르',
    'Hongkong':
        '홍콩',
    'Sydney':
        '시드니',
    'Name nicht auflösbar':
        '이름을 확인할 수 없음',
    'Start mit Administratorrechten fehlgeschlagen (Fehler {code}).':
        '관리자 권한으로 시작하지 못했습니다(오류 {code}).',
    'Abgebrochen (keine Administratorrechte erteilt).':
        '취소됨(관리자 권한이 부여되지 않음).',
    'Fehler: {error}':
        '오류: {error}',
    'Statistik':
        '통계',
    'Log':
        '로그',
    'Maps':
        '맵',
    'Map':
        '맵',
    'Runden':
        '라운드',
    'Ø Dauer':
        '평균 길이',
    'Letzte Runden':
        '최근 라운드',
    'Gesamter Zeitraum':
        '전체 기간',
    'Heute':
        '오늘',
    'Diese Woche':
        '이번 주',
    'Dieser Monat':
        '이번 달',
    'Dieses Jahr':
        '올해',
    'Alle Regionen':
        '모든 지역',
    'Alle Killer':
        '모든 살인마',
    'Häufigste Map':
        '가장 많이 나온 맵',
    'Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen bisherigen Runden.':
        '선택한 이름(스킨 또는 새 살인마)은 이제부터 선택한 살인마로 집계됩니다 – 지난 라운드에도 적용됩니다.',
    'Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen wurden.':
        '직접 지정한 살인마를 모두 제거합니다. 이름은 다시 읽은 그대로 표시됩니다.',
    'Zuordnen':
        '지정',
    'Warte auf Map':
        '맵 대기 중',
    'Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf Map“, darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, wenn du die Karte selbst ausgeblendet hast.':
        'DBD가 실행 중이고 맵이 표시되지 않으면 오버레이에 작은 카드가 표시됩니다: ‘맵 대기 중’, 그 아래에 검색/로비(예: ‘검색 중: 02:13 · Nurse’) 또는 마지막 라운드. 맵을 직접 숨긴 경우에는 표시되지 않습니다.',
    'Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen':
        '맵이 없으면 ‘맵 대기 중’과 로비 상태 표시',
    'Killer der Runde:':
        '라운드의 살인마:',
    'Killer setzen':
        '살인마 지정',
    'Notiz zum Killer:':
        '살인마 메모:',
    'Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden':
        '이 시간대({span}시)에 가장 빠름: {region} – 대기 {wait}(중앙값), {n}라운드',
    'Ø {ping} ms':
        'Ø {ping}ms',
    'danach {region} ({wait})':
        '다음 {region}({wait})',
    'Notiz speichern':
        '메모 저장',
    'Notiz zu {killer} gespeichert.':
        '{killer} 메모가 저장되었습니다.',
    'Notiz zu {killer} gelöscht.':
        '{killer} 메모가 제거되었습니다.',
    'Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der Map-Notiz, sobald dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der Lobby). Leer speichern löscht sie.':
        '선택한 살인마에 대한 내 메모(예: ‘민첩함 – 창틀 넘지 말 것’). 이 살인마가 라운드에 있으면(내 살인마 또는 생존자일 때 로비의 살인마) 게임에서 맵 메모 아래에 표시됩니다. 비워서 저장하면 제거됩니다.',
    'Killer konnte nicht gespeichert werden: {error}':
        '살인마를 저장할 수 없습니다: {error}',
    'Killer für {map} ({when}) auf {killer} gesetzt.':
        '{map}({when})의 살인마가 {killer}(으)로 지정되었습니다.',
    'Map der Runde:':
        '라운드의 맵:',
    'Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, eigener Rekord und die Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.':
        '선택한 라운드에만 맵을 지정합니다 – 배너를 잘못 읽었을 때. 통계, 내 기록, 매치 데이터 연결이 함께 바뀌며, 녹화 파일 이름은 그대로 유지됩니다.',
    'Map setzen':
        '맵 지정',
    'Map konnte nicht gespeichert werden: {error}':
        '맵을 저장할 수 없습니다: {error}',
    'Map der Runde vom {when} auf {map} gesetzt.':
        '{when} 라운드의 맵이 {map}(으)로 지정되었습니다.',
    'Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie fälschlich als Survivor gezählt wurde oder der Name falsch gelesen wurde.':
        '선택한 라운드에만 살인마를 지정하고 살인마 라운드로 집계합니다 – 예를 들어 생존자로 잘못 집계되었거나 이름을 잘못 읽었을 때.',
    'Zuordnungen löschen':
        '지정 삭제',
    '„{name}“ zählt jetzt als {killer}.':
        '‘{name}’은(는) 이제 {killer}(으)로 집계됩니다.',
    'Alle eigenen Killer-Zuordnungen löschen?':
        '직접 지정한 살인마를 모두 삭제할까요?',
    'Killer-Zuordnungen gelöscht.':
        '살인마 지정이 삭제되었습니다.',
    'ohne Region':
        '지역 없음',
    'Anteil':
        '비율',
    'Wann':
        '언제',
    'Dauer':
        '길이',
    'Alle Runden löschen …':
        '모든 라운드 삭제 …',
    'Runde löschen':
        '라운드 삭제',
    'Ø {kills} Kills · {n} Runden':
        '평균 {kills}처치 · {n}라운드',
    'Killer: Ø {kills} Kills, {four}× 4K ({n})':
        '살인마: 평균 {kills}처치, 4킬 {four}회({n})',
    'Survivor: {share} entkommen ({n})':
        '생존자: {share} 탈출({n})',
    '{share} entkommen · {n} Runden':
        '{share} 탈출 · {n}라운드',
    'Eigene Bilanz unter dem Timer':
        '타이머 아래에 내 기록',
    'Eigene Notiz unter dem Timer':
        '타이머 아래에 내 메모',
    'Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.':
        '라운드 타이머 아래에 이 맵에 대한 내 메모를 표시합니다 – 맵 페이지에서 작성(맵 클릭 또는 오른쪽 클릭 → ‘메모 편집 …’), 최대 네 줄.',
    'Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer gezeigt (höchstens vier Zeilen). Leer = keine Notiz.':
        '이 맵에 대한 메모 – 입력하는 동안 저장되고 게임에서 타이머 아래에 표시됩니다(최대 네 줄). 비워 두면 메모 없음.',
    'Eigene Notiz (im Spiel unter dem Timer)':
        '내 메모(게임에서 타이머 아래)',
    'z. B. Shack links vom Main, Gen im Keller …':
        '예: 메인 건물 왼쪽에 판잣집, 지하실에 발전기 …',
    'Notiz bearbeiten …':
        '메모 편집 …',
    'Map-Stile':
        '맵 스타일',
    'Alle auf einmal':
        '한 번에 모두',
    'Kartenstile für {map} werden im Hintergrund erstellt.':
        '{map}의 맵 스타일을 백그라운드에서 만드는 중입니다.',
    'Kartenstil {style} für {map} wird im Hintergrund erstellt.':
        '{map}의 맵 스타일 {style}을(를) 백그라운드에서 만드는 중입니다.',
    'Eigene Notiz':
        '내 메모',
    'Eigene Notiz: {note}':
        '내 메모: {note}',
    'Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.':
        '라운드 타이머 아래에 지금까지 이 맵에서의 성적을 표시합니다: 살인마일 때 평균 처치 수, 생존자일 때 탈출 비율 – 통계 페이지 데이터가 있는 라운드 기준, 3라운드부터.',
    'Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch erkannt wurde. Fragt vorher nach.':
        '선택한 라운드를 통계에서 제거합니다 – 예를 들어 매치 도중 맵을 잘못 읽었을 때. 먼저 묻습니다.',
    'Runde {what} aus der Statistik löschen?':
        '{what} 라운드를 통계에서 삭제할까요?',
    'Runde konnte nicht gelöscht werden: {error}':
        '라운드를 삭제할 수 없습니다: {error}',
    'Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte noch einmal auswählen.':
        '아무것도 삭제하지 않았습니다: 그사이에 이 라운드들이 변경되었습니다. 다시 선택하세요.',
    'Runde gelöscht: {map} ({when}).':
        '라운드 삭제됨: {map}({when}).',
    'Noch keine Runden gespeichert.':
        '아직 저장된 라운드가 없습니다.',
    'Alle Runden löschen':
        '모든 라운드 삭제',
    'Alle gespeicherten Runden löschen? Vorher wird eine Kopie in {folder}/ angelegt.':
        '저장된 라운드를 모두 삭제할까요? 먼저 사본이 {folder}/에 저장됩니다.',
    'Es sind keine Runden gespeichert.':
        '저장된 라운드가 없습니다.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden – die Runden bleiben gespeichert.':
        '{folder}/에 사본을 만들 수 없습니다 – 라운드는 그대로 저장되어 있습니다.',
    '1 Änderung wartet noch: anwenden und DBD neu starten.':
        '변경 1건 대기 중: 적용하고 DBD를 다시 시작하세요.',
    '{n} Änderungen warten noch: anwenden und DBD neu starten.':
        '변경 {n}건 대기 중: 적용하고 DBD를 다시 시작하세요.',
    'Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine Montage (mehrere markieren: Strg- oder Umschalt-Klick).':
        '선택한 라운드나 클립을 큰 편집기에서 차례로 하나의 몽타주로 엽니다(여러 개 선택: Ctrl 또는 Shift 클릭).',
    'Ursache: {cause}':
        '원인: {cause}',
    'Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.':
        '선택한 지역이 없습니다 – ‘선택 적용’을 하려면 하나 이상 선택하세요.',
    'Anwenden':
        '적용',
    'Freigeben':
        '차단 해제',
    'Importieren':
        '가져오기',
    'Markieren':
        '선택',
    "Runde läuft noch":
        "라운드가 아직 진행 중입니다",
    "Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und bleibt erhalten.":
        "지금 Fog Scout를 종료하면 이 라운드는 끝까지 기록되지 않습니다. 진행 중인 녹화는 여기서 끝나고 보관됩니다.",
    "Weiterlaufen lassen":
        "계속 실행",
    'Trotzdem beenden':
        '그래도 종료',
    'Rundenverlauf gelöscht.':
        '라운드 기록이 삭제되었습니다.',
    'Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, vorher kommt eine Kopie in den Ordner backup.':
        '저장된 모든 라운드(rounds.jsonl 파일)를 삭제합니다 – 확인 후, 먼저 사본이 백업 폴더에 저장됩니다.',
    'Leeren':
        '지우기',
    'Log-Datei öffnen':
        '로그 파일 열기',
    'Sprache und Darstellung':
        '언어 및 모양',
    'Wirkt nach dem nächsten Start des Programms.':
        '다음에 프로그램을 시작할 때 적용됩니다.',
    'Sprache geändert – wirkt nach dem nächsten Start des Programms.':
        '언어가 바뀌었습니다 – 다음에 프로그램을 시작할 때 적용됩니다.',
    'Dark Mode':
        '다크 모드',
    'Hotkeys':
        '단축키',
    'Standard':
        '기본값',
    'Zum Ändern anklicken und die neue Tastenkombination drücken.':
        '클릭해서 바꾼 다음 새 키 조합을 누르세요.',
    'Start und Infobereich':
        '시작 및 알림 영역',
    'Beim Minimieren in den Infobereich':
        '알림 영역으로 최소화',
    'Mit Windows starten':
        'Windows와 함께 시작',
    'Updates':
        '업데이트',
    'Beim Start Updates installieren':
        '시작할 때 업데이트 설치',
    'nur über start.bat bzw. die Desktop-Verknüpfung; eigene Änderungen werden nie überschrieben':
        'start.bat 또는 바탕 화면 바로 가기로 시작할 때만. 직접 수정한 내용은 절대 덮어쓰지 않습니다',
    'Eigene Map-Zuordnungen':
        '직접 지정한 맵',
    'Jetzt nach Updates suchen':
        '지금 업데이트 확인',
    'Aktualisieren und neu starten':
        '업데이트 후 다시 시작',
    'Suche nach Updates …':
        '업데이트를 확인하는 중 …',
    "Bei neuem Update":
        "새 업데이트가 있을 때",
    "Pop-up zeigen":
        "팝업 표시",
    "Automatisch installieren":
        "자동으로 설치",
    "Nicht suchen":
        "확인 안 함",
    "Update verfügbar":
        "업데이트 있음",
    "Fog Scout {version} ist da – zum Installieren das Fenster öffnen.":
        "Fog Scout {version}이(가) 나왔습니다 – 설치하려면 창을 여세요.",
    "Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst sich danach und startet neu.":
        "Fog Scout {version}(빌드 {build})이(가) 나왔습니다. 지금 다운로드하여 설치할까요? 그런 다음 프로그램이 종료되고 다시 시작됩니다.",
    "Die automatische Installation dieses Updates ist nicht durchgelaufen.":
        "이 업데이트의 자동 설치가 완료되지 않았습니다.",
    "Update auf Fog Scout {version}":
        "Fog Scout {version}(으)로 업데이트",
    "Download":
        "다운로드",
    "Prüfung":
        "확인",
    "Installation":
        "설치",
    "Wird heruntergeladen":
        "다운로드 중",
    "Bereit zum Installieren":
        "설치 준비 완료",
    "Wird installiert":
        "설치 중",
    "Warten auf deine Zustimmung":
        "허용을 기다리는 중",
    "Update unterbrochen":
        "업데이트가 중단되었습니다",
    "Erneut versuchen":
        "다시 시도",
    "Minimieren":
        "최소화",
    "{got} von {total} MB":
        "{got} / {total} MB",
    "noch etwa {n} s":
        "약 {n}초 남음",
    "noch etwa {n} min":
        "약 {n}분 남음",
    "Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter.":
        "설치 프로그램이 변경하도록 허용할지 Windows가 묻습니다. “예”를 누르면 계속됩니다.",
    "Windows fragt nach Administratorrechten …": "Windows가 관리자 권한을 묻고 있습니다…",
    "Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet Fog Scout neu.":
        "Fog Scout가 곧 종료됩니다. 이후 설치 프로그램이 진행 상황을 표시하고 Fog Scout를 다시 시작합니다.",
    "Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind.":
        "DBD, 녹화, 편집기가 모두 닫히면 설치됩니다.",
    "Später":
        "나중에",
    'Update-Prüfung fehlgeschlagen: {error}':
        '업데이트 확인 실패: {error}',
    'Kein Update – Version {version} (Build {build}) ist aktuell.':
        '업데이트 없음 – 버전 {version}(빌드 {build})이 최신입니다.',
    'Update verfügbar: {old} → {new} (Build {build}).':
        '업데이트 있음: {old} → {new}(빌드 {build}).',
    'Lade Update …':
        '업데이트를 다운로드하는 중 …',
    'GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.':
        'GitHub가 지금 응답하지 않습니다(HTTP {code}) – 몇 분 후에 다시 시도하세요.',
    'Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.':
        'GitHub에서 응답이 없습니다(시간 초과/연결) – 나중에 다시 시도하세요.',
    'GitHub antwortet nicht – neuer Versuch {n} von {total} …':
        'GitHub가 응답하지 않습니다 – 시도 {n}/{total} …',
    'Lade Update … {pct} %':
        '업데이트를 다운로드하는 중 … {pct}%',
    'Update nicht geladen: {error}':
        '업데이트를 다운로드하지 못했습니다: {error}',
    'Update {version} (Build {build}) geladen und geprüft.':
        '업데이트 {version}(빌드 {build})을 다운로드하고 검사했습니다.',
    'Update installieren':
        '업데이트 설치',
    'Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt installieren? Das Programm schliesst sich und startet danach neu.':
        'Fog Scout {version}(빌드 {build})을 다운로드하고 SHA-256으로 검사했습니다. 지금 설치할까요? 프로그램이 종료된 후 다시 시작됩니다.',
    'Installieren':
        '설치',
    'Programm schliesst sich und installiert das Update …':
        '프로그램을 종료하고 업데이트를 설치합니다 …',
    'Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder fehlt. Bitte das Update noch einmal laden.':
        '업데이트가 시작되지 않았습니다: 다운로드 후 설치 파일이 바뀌었거나 없습니다. 업데이트를 다시 다운로드하세요.',
    'Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen ({error}). Bitte das Update noch einmal laden.':
        '업데이트가 시작되지 않았습니다: 설치 파일을 안전하게 배치할 수 없습니다({error}). 업데이트를 다시 다운로드하세요.',
    'Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). Erneut versuchen oder das Setup selbst starten:\n{path}':
        '설치 프로그램을 시작할 수 없습니다(관리자 확인을 취소했나요?). 다시 시도하거나 설치 프로그램을 직접 시작하세요:\n{path}',
    'Neustart nicht möglich: {error}':
        '다시 시작할 수 없습니다: {error}',
    'Nur unter Windows: bitte das Programm über start.bat neu starten.':
        'Windows 전용: start.bat으로 프로그램을 다시 시작하세요.',
    'Programm startet neu und installiert das Update …':
        '프로그램을 다시 시작하고 업데이트를 설치합니다 …',
    'Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert wird erst mit „Aktualisieren und neu starten“.':
        'GitHub에 새 버전이 있는지 묻습니다(이 클릭 때만). ‘업데이트 후 다시 시작’을 눌러야만 설치됩니다.',
    'Beendet das Programm und startet es über start.bat neu – dabei wird das Update installiert. Die installierte Version lädt das Setup, prüft es per SHA-256 und fragt vor dem Installieren.':
        '프로그램을 종료하고 start.bat으로 다시 시작합니다 – 이때 업데이트가 설치됩니다. 설치된 버전은 설치 프로그램을 다운로드해 SHA-256으로 검사하고 설치 전에 묻습니다.',
    'Alle löschen':
        '모두 삭제',
    'Datenordner öffnen':
        '데이터 폴더 열기',
    'Karten-Ordner öffnen':
        '맵 폴더 열기',
    'liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.':
        '게임에서는 화면 픽셀과 창 정보만 읽으며, 게임에 입력을 보내지 않습니다.',
    'Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene Gefahr (siehe LICENSE).':
        'Behaviour Interactive가 승인하지 않은 비공식 팬 도구입니다 – 사용에 따른 책임은 본인에게 있습니다(LICENSE 참조).',
    'Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca Fontanot (DBD Map Overlay).':
        '맵 이미지: Lethia, diesermerlin(hens333.com/callouts, Hens의 허락을 받음) · 맵 이름: Luca Fontanot(DBD Map Overlay).',
    'Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen.':
        '없음. 알 수 없는 맵 이름은 매치 후 메인 창에서 지정할 수 있습니다.',
    'Eigene Zuordnungen':
        '직접 지정',
    'Alle eigenen Map-Zuordnungen löschen?':
        '직접 지정한 맵을 모두 삭제할까요?',
    'Eigene Map-Zuordnungen gelöscht.':
        '직접 지정한 맵이 삭제되었습니다.',
    'Spielsprachen: {langs}':
        '게임 언어: {langs}',
    'Wird eingerichtet …':
        '설정하는 중 …',
    'Startet ab jetzt mit Windows im Infobereich.':
        '이제부터 Windows와 함께 알림 영역에서 시작합니다.',
    'Startet nicht mehr mit Windows.':
        '더 이상 Windows와 함께 시작하지 않습니다.',
    'Startet ab jetzt mit Windows im Infobereich (abschaltbar unter Einstellungen → Allgemein).':
        '이제부터 Windows와 함께 알림 영역에서 시작합니다(설정 → 일반에서 끌 수 있음).',
    'Autostart mit Windows fehlgeschlagen: {error}':
        'Windows와 함께 시작하도록 설정할 수 없습니다: {error}',
    'Fehlgeschlagen: {error}':
        '실패: {error}',
    'Nur unter Windows.':
        'Windows 전용.',
    'Einrichtung der Verknüpfung fehlgeschlagen: {error}':
        '바로 가기 설정 실패: {error}',
    'Verknüpfung erstellt: {path}':
        '바로 가기 생성됨: {path}',
    'Aufgabe konnte nicht angelegt werden: {error}':
        '예약된 작업을 만들 수 없습니다: {error}',
    'Verknüpfung konnte nicht angelegt werden: {error}':
        '바로 가기를 만들 수 없습니다: {error}',
    'Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.':
        '알림 영역 아이콘을 사용할 수 없습니다({error}) – 최소화는 평소처럼 작동합니다.',
    'Öffnen nur unter Windows: {path}':
        '열기는 Windows에서만 작동합니다: {path}',
    'Kann {path} nicht öffnen: {error}':
        '{path}을(를) 열 수 없습니다: {error}',
    'Fenster öffnen':
        '창 열기',
    'Beenden':
        '종료',
    'Hotkey: {keys}':
        '단축키: {keys}',
    'Hotkey {keys} ({action}) nicht verfügbar: {why}.':
        '단축키 {keys}({action})을(를) 사용할 수 없습니다: {why}.',
    '{n} Hotkey(s) nicht verfügbar – siehe Log.':
        '단축키 {n}개를 사용할 수 없습니다 – 로그 참조.',
    '– aus –':
        '– 꺼짐 –',
    'Tasten drücken …':
        '키를 누르세요 …',
    'Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus.':
        '새 조합을 누르세요 – Esc는 취소, Delete는 단축키를 끕니다.',
    '{keys} ist schon „{action}“ – andere wählen.':
        '{keys}은(는) 이미 ‘{action}’에 사용 중입니다 – 다른 키를 선택하세요.',
    'aus':
        '꺼짐',
    'an':
        '켜짐',
    'Hotkey {action}: {keys}.':
        '단축키 {action}: {keys}.',
    'Standard-Hotkeys wiederhergestellt.':
        '기본 단축키가 복원되었습니다.',
    'Strg':
        'Ctrl',
    'Taste „{key}“ geht nicht als Hotkey':
        '‘{key}’ 키는 단축키로 사용할 수 없습니다',
    'Bitte mit Strg und/oder Alt kombinieren':
        'Ctrl 및/또는 Alt와 함께 사용하세요',
    'schon von einem anderen Programm belegt':
        '이미 다른 프로그램에서 사용 중',
    'keine gültige Tastenkombination':
        '올바른 키 조합이 아님',
    'Für „{map}“ gibt es kein Bild.':
        '‘{map}’의 이미지가 없습니다.',
    'Bild konnte nicht geladen werden: {path} ({error})':
        '이미지를 불러올 수 없습니다: {path}({error})',
    'Map gewählt: {map}':
        '맵 선택됨: {map}',
    'Noch keine Map gewählt.':
        '아직 선택한 맵이 없습니다.',
    'Overlay eingeblendet.':
        '오버레이 표시됨.',
    'Overlay ausgeblendet.':
        '오버레이 숨겨짐.',
    '„{map}“ hat nur ein Layout.':
        '‘{map}’에는 레이아웃이 하나뿐입니다.',
    'Layout manuell gewechselt':
        '레이아웃을 직접 바꿈',
    'Scanne den Bildschirm nach Map- oder Realm-Namen …':
        '화면에서 맵 또는 렐름 이름을 스캔하는 중 …',
    'Testanzeige':
        '테스트 표시',
    'Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – nochmal drücken beendet den Test.':
        '테스트: 시스템 값, ‘오늘’, 음악과 함께(아무것도 없으면 예시 값) 오버레이를 평소 위치에 10초 동안 표시합니다 – 다시 누르면 테스트가 끝납니다.',
    'Links':
        '왼쪽',
    'Mittig':
        '가운데',
    'Rechts':
        '오른쪽',
    'Im Balken':
        '여백 안',
    'Abstand':
        '간격',
    'Zeile CPU (Temperatur, Last)':
        'CPU 행(온도, 부하)',
    'Zeile GPU (Temperatur, Last)':
        'GPU 행(온도, 부하)',
    'Zeile Hotspot / GPU-Speicher (HWiNFO)':
        '핫스팟 / GPU 메모리 행(HWiNFO)',
    'Zeile VRAM':
        'VRAM 행',
    'Zeile RAM':
        'RAM 행',
    'Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.':
        '시스템 값의 행 켜기/끄기. ‘CPU/GPU 스로틀링’ 경고는 항상 표시됩니다.',
    'Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.':
        '시스템 값의 행 켜기/끄기 – 핫스팟과 메모리 정션은 HWiNFO가 있을 때만 표시됩니다.',
    'Zeile in den Systemwerten an/aus.':
        '시스템 값의 행 켜기/끄기.',
    'Test beendet.':
        '테스트가 끝났습니다.',
    'Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert).':
        '진단 정보를 클립보드에 복사했습니다(diagnose.txt로도 저장됨).',
    'Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü (Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey.':
        '모든 요소를 마우스로 끌어 옮기세요(게임 또는 미리 보기에서): 맵, 정보, 시스템 값, 오늘, 입력, 음악. 요소를 오른쪽 클릭 = 메뉴(숨기기, 위치 초기화, 잠금), Ctrl+마우스 휠 = 크기. 그다음 ‘완료’ 또는 단축키.',
    '{name} wieder an seinem üblichen Platz.':
        '{name}이(가) 원래 위치로 돌아갔습니다.',
    'Karte':
        '맵',
    'Systemwerte':
        '시스템 값',
    'Musik':
        '음악',
    'Eingaben':
        '입력',
    'Verschieben aktiv – ziehen (rastet ein, Alt = frei), Pfeiltasten = fein, Ecke/Strg+Mausrad = Grösse, Rechtsklick = Menü':
        '이동 켜짐 – 끌기(맞춤, Alt = 자유), 화살표 키 = 미세 조정, 모서리/Ctrl+휠 = 크기, 오른쪽 클릭 = 메뉴',
    'Position zurücksetzen':
        '위치 초기화',
    'Rückgängig':
        '실행 취소',
    'Karte darf grösser als der Balken werden':
        '맵이 여백보다 커질 수 있음',
    'Alle Maps gleich gross':
        '모든 맵을 같은 크기로',
    'Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.':
        '모든 맵이 같은 정사각형 안에 들어갑니다. 긴 쪽 변이 크기 슬라이더와 같은 크기가 되며, 가로로 넓은 맵도 마찬가지입니다. 크기 변경(슬라이더, 단축키, Ctrl+휠)은 표시된 맵만이 아니라 모든 맵에 적용되고, 맵별 개별 크기는 쓰이지 않습니다. 창 크기별로 기억됩니다.',
    'Realm und Map-Name im Kopf der Karte':
        '카드 머리글에 영역과 맵 이름 표시',
    'Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.':
        '끔: 카드에 영역과 맵 이름이 표시되지 않고 맵 그림과 줄만 표시됩니다. 클래식 스타일에서는 맵 그림에 그려진 이름이 잘립니다.',
    'alle Maps':
        '모든 맵',
    'Karte füllt den Balken aus':
        '맵이 여백을 채움',
    'Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der Bildhöhe).':
        '맵 크기 제한을 없앱니다: 맵이 검은 여백보다 넓으면 여백의 바깥쪽 가장자리에 붙은 채 게임 화면 안으로 들어갑니다. 끄기: 맵이 여백보다 넓어지지 않습니다(3440×1440에서 높이의 약 31%).',
    'Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.':
        '맵이 검은 여백을 왼쪽에서 오른쪽까지 채울 때까지 커집니다(가장자리와의 간격 제외). 이때 크기 슬라이더는 적용되지 않습니다. 세로로 긴 맵은 화면 높이에서 멈춥니다.',
    'Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.':
        '마지막 위치 또는 크기 변경(맵, 시스템 값, 음악)을 되돌립니다 – 이 페이지에서 Ctrl+Z로도 가능합니다. 한 번 끌기는 한 단계로 계산됩니다.',
    'Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild 3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.':
        'DBD 창 크기마다(예: 전체 화면 3440×1440과 더 작은 창) 모든 요소의 위치와 크기를 따로 기억하고, DBD가 그 크기로 실행되면 자동으로 불러옵니다.',
    'Nichts rückgängig zu machen.':
        '되돌릴 것이 없습니다.',
    'Position/Grösse rückgängig gemacht.':
        '위치/크기를 되돌렸습니다.',
    'Position und Grösse je DBD-Fenstergrösse merken':
        'DBD 창 크기별로 위치와 크기 기억',
    'DBD-Fenster {size}: Layout für diese Grösse geladen.':
        'DBD 창 {size}: 이 크기의 레이아웃을 불러왔습니다.',
    'DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.':
        'DBD 창 {size}: 새 크기 – 이제부터 이 크기의 레이아웃을 기억합니다.',
    'Position zurückgesetzt (automatisch).':
        '위치가 초기화되었습니다(자동).',
    'keine Map':
        '맵 없음',
    'ausgeblendet':
        '숨겨짐',
    'Menü offen':
        '메뉴 열림',
    'aktives Fenster ist {window}':
        '활성 창: {window}',
    'DBD-Fenster {w}×{h}':
        'DBD 창 {w}×{h}',
    'Bildschirm':
        '화면',
    'Overlay sichtbar bei {pos} über {src}.':
        '오버레이가 {src} 위 {pos}에 표시됩니다.',
    'Overlay pausiert: {reason}.':
        '오버레이 일시 중지: {reason}.',
    '{text} – Details in fogscout.log':
        '{text} – 자세한 내용은 fogscout.log',
    '{text} ({n}× seit {since}) – Details in fogscout.log':
        '{text}({since} 이후 {n}회) – 자세한 내용은 fogscout.log',
    'Erkennung neu gestartet ({n}/{total})':
        '인식 다시 시작됨({n}/{total})',
    'Map-Banner gefunden, lese …':
        '맵 배너를 찾았습니다. 읽는 중 …',
    'automatisch erkannt ({p})':
        '자동 인식됨({p})',
    'Layout {n} ({p})':
        '레이아웃 {n}({p})',
    'Rundentimer gestartet.':
        '라운드 타이머가 시작되었습니다.',
    'Rundentimer gestoppt: {time}.':
        '라운드 타이머 중지: {time}.',
    'Erkannt: {map} – gelesen „{name}“ / „{realm}“':
        '인식됨: {map} – ‘{name}’ / ‘{realm}’ 읽음',
    'Layout unsicher – falls falsch: Layout-Knopf oder {keys}.':
        '레이아웃 불확실 – 틀렸다면: 레이아웃 버튼 또는 {keys}.',
    'Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner gibt es nur am Rundenstart, und die Lesung war nicht eindeutig.':
        '라운드 도중 ‘{name}’ / ‘{realm}’을(를) 읽었습니다(가장 가까운 맵: {map}) – 무시됨: 맵 배너는 라운드 시작 때만 나타나며, 읽은 결과가 명확하지 않았습니다.',
    'Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen oder mit „Zuordnen …“ dauerhaft zuordnen.':
        '배너는 보였지만 알려진 맵이 아닙니다: ‘{text}’. 맵을 직접 선택하거나 ‘지정 …’으로 영구히 지정하세요.',
    'Runde vorbei ({reason}) – Overlay ausgeblendet.':
        '라운드 종료({reason}) – 오버레이 숨겨짐.',
    'Runde vorbei ({reason}).':
        '라운드 종료({reason}).',
    'Menü offen – Overlay pausiert.':
        '메뉴 열림 – 오버레이 일시 중지.',
    'Zurück im Spiel – Overlay wieder sichtbar.':
        '게임으로 돌아옴 – 오버레이가 다시 표시됩니다.',
    'Die Erkennung ist abgestürzt – Details in fogscout.log':
        '인식 기능이 중단되었습니다 – 자세한 내용은 fogscout.log',
    'Die Erkennung ist abgestürzt:':
        '인식 기능이 중단되었습니다:',
    'Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.':
        '인식 기능이 중단되었습니다 – Fog Scout를 다시 시작하세요.',
    'Nichts gefunden':
        '찾은 것 없음',
    'Runde gilt jetzt für {map} (vorher {old}).':
        '이제 이 라운드는 {map}(으)로 집계됩니다(이전: {old}).',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird nichts gespeichert.':
        'settings.json을 읽을 수 없습니다({error}) – 기본값을 불러왔습니다. 다시 시작할 때까지 아무것도 저장되지 않습니다.',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als settings.json.broken daneben.':
        'settings.json을 읽을 수 없습니다({error}) – 기본값을 불러왔고, 이전 파일은 settings.json.broken으로 보관했습니다.',
    'Scan fehlgeschlagen: {error}':
        '스캔 실패: {error}',
    'per Scan gefunden: „{text}“':
        '스캔으로 찾음: ‘{text}’',
    'Scan ({s} s): {map}':
        '스캔({s}초): {map}',
    'Realm „{realm}“ hat nur diese Map':
        '렐름 ‘{realm}’에는 이 맵만 있습니다',
    'Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.':
        '스캔: 렐름 ‘{realm}’을(를) 찾았습니다 – 목록에서 맵을 선택하세요.',
    'Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.':
        '스캔({s}초): 화면에 맵 또는 렐름 이름이 없습니다.',
    'Ergebnisbildschirm':
        '결과 화면',
    'Lobby/Menü':
        '로비/메뉴',
    'Ladebildschirm':
        '로딩 화면',
    'Clip wird geladen …':
        '클립을 불러오는 중 …',
    'Vorschaubild und Zeitleiste kommen aus der Aufnahme.':
        '미리 보기 이미지와 타임라인을 녹화에서 읽습니다.',
    '{n} von {total} Bildern':
        '이미지 {n}/{total}',
    'Lädt länger als erwartet – das Fenster ist trotzdem bedienbar.':
        '예상보다 오래 걸립니다 – 창은 그래도 작동합니다.',
    'DBD wurde geschlossen':
        'DBD가 닫혔습니다',
    'Menü/Lobby (Mauszeiger lange sichtbar)':
        '메뉴/로비(마우스 포인터가 오래 보임)',
    'keine Map angezeigt':
        '표시된 맵 없음',
    'Runde vorbei ({reason})':
        '라운드 종료({reason})',
    'wartet, bis du im Match bist (Map manuell gewählt)':
        '매치에 들어갈 때까지 대기 중(맵을 직접 선택함)',
    'Menü offen – Overlay pausiert':
        '메뉴 열림 – 오버레이 일시 중지',
    'im Match':
        '매치 중',
    'Ausblenden nach der Runde aus':
        '라운드 후 숨기기 꺼짐',
    'Mauszeiger-Hinweis aus':
        '마우스 포인터 신호 꺼짐',
    'Mauszeiger-Hinweis ab dem nächsten Map-Banner':
        '다음 맵 배너부터 마우스 포인터 신호 사용',
    'Mauszeiger: –':
        '마우스 포인터: –',
    'Mauszeiger sichtbar':
        '마우스 포인터 보임',
    'Mauszeiger verborgen':
        '마우스 포인터 숨겨짐',
    'Runde vorbei – wartet auf die nächste Map':
        '라운드 종료 – 다음 맵을 기다리는 중',
    'Automatische Erkennung ist aus':
        '자동 인식이 꺼져 있습니다',
    'DBD ist minimiert':
        'DBD가 최소화되어 있습니다',
    'DBD gefunden ({w}×{h}) – warte auf Map-Banner':
        'DBD를 찾았습니다({w}×{h}) – 맵 배너를 기다리는 중',
    'DBD nicht gefunden – Erkennung startet, sobald DBD läuft':
        'DBD를 찾을 수 없습니다 – DBD가 실행되면 인식이 시작됩니다',
    'Bildschirmaufnahme fehlgeschlagen: {error}':
        '화면 캡처 실패: {error}',
    'Aufnahme ist schwarz – DBD im Modus „Fenster-Vollbild“ betreiben':
        '캡처가 검은색입니다 – DBD를 ‘창 모드 전체 화면’으로 실행하세요',
    'Fensteraufnahme nicht möglich, nutze Bildschirmaufnahme ({error})':
        '창 캡처를 할 수 없어 화면 캡처를 사용합니다({error})',
    'DBD im Hintergrund – Fensteraufnahme aktiv: die Map wird auch erkannt, wenn andere Fenster darüber liegen.':
        'DBD가 백그라운드에 있음 – 창 캡처 활성: 다른 창이 가려도 맵을 인식합니다.',
    'Rundenende-Erkennung für die gewählte Map ist jetzt aktiv.':
        '선택한 맵의 라운드 종료 인식이 이제 활성화되었습니다.',
    'Mauszeiger war beim Map-Banner sichtbar – Menü-Erkennung per Mauszeiger ist für diese Runde aus.':
        '맵 배너 때 마우스 포인터가 보였습니다 – 이번 라운드에는 마우스 포인터로 메뉴를 인식하지 않습니다.',
    'Map zuordnen':
        '맵 지정',
    'Gelesen: „{text}“':
        '읽음: ‘{text}’',
    'Welche Map war das? Der Name wird künftig automatisch erkannt.':
        '어떤 맵이었나요? 이제부터 이 이름을 자동으로 인식합니다.',
    'Bitte eine Map auswählen.':
        '맵을 선택하세요.',
    'Abbrechen':
        '취소',
    '„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).':
        '‘{text}’은(는) 이제 {map}(으)로 인식됩니다(직접 지정).',
    'zugeordnet: „{text}“':
        '지정됨: ‘{text}’',
    'Der gelesene Text ist zu kurz.':
        '읽은 텍스트가 너무 짧습니다.',
    'Unbekannte Map.':
        '알 수 없는 맵입니다.',
    '„{text}“ ist schon der Name von {map}.':
        '‘{text}’은(는) 이미 {map}의 이름입니다.',
    'Kartenbild hinzufügen':
        '맵 이미지 추가',
    'eigenes Bild':
        '내 이미지',
    'Kartenbild gespeichert: {path}':
        '맵 이미지 저장됨: {path}',
    'Eigenes Kartenbild für {map} gespeichert: {path}':
        '{map}의 내 맵 이미지 저장됨: {path}',
    'wird ab jetzt automatisch erkannt.':
        '이제부터 자동으로 인식됩니다.',
    'Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.':
        '{map}의 내 맵 이미지가 삭제되었습니다 – 기본 제공 이미지가 다시 사용됩니다.',
    'Bitte den Namen der Map eingeben.':
        '맵 이름을 입력하세요.',
    '„{name}“ gibt es schon ({map}) – dann „Bild einer vorhandenen Map ersetzen“ wählen.':
        '‘{name}’은(는) 이미 있습니다({map}) – 대신 ‘기존 맵의 이미지 교체’를 선택하세요.',
    'Noch kein Bild gewählt (PNG, JPG, WebP, GIF)':
        '아직 선택한 이미지가 없습니다(PNG, JPG, WebP, GIF)',
    'Für welche Map?':
        '어떤 맵에 사용하나요?',
    'Ergebnis':
        '결과',
    'Eigenes Bild löschen':
        '내 이미지 삭제',
    'Speichern':
        '저장',
    'Bilder':
        '이미지',
    'Kartenbild wählen':
        '맵 이미지 선택',
    'Für diese Map lässt sich kein Bild speichern.':
        '이 맵에는 이미지를 저장할 수 없습니다.',
    'Erst ein Bild wählen.':
        '먼저 이미지를 선택하세요.',
    'Das ist kein lesbares Bild: {error}':
        '읽을 수 있는 이미지가 아닙니다: {error}',
    'Bild konnte nicht verarbeitet werden: {error}':
        '이미지를 처리할 수 없습니다: {error}',
    'Speichern fehlgeschlagen: {error}':
        '저장 실패: {error}',
    'Eigenes Bild für „{map}“ löschen?':
        '‘{map}’의 내 이미지를 삭제할까요?',
    'Löschen fehlgeschlagen: {error}':
        '삭제 실패: {error}',
    'Bild wählen …':
        '이미지 선택 …',
    'Bild einer vorhandenen Map ersetzen':
        '기존 맵의 이미지 교체',
    'Neue Map (fehlt im Programm)':
        '새 맵(프로그램에 없음)',
    'Name':
        '이름',
    'Name so, wie er im Map-Banner steht – dann wird die Map automatisch erkannt.':
        '맵 배너에 표시되는 이름 – 그러면 맵이 자동으로 인식됩니다.',
    'Hintergrund entfernen (Dunkelblau und Graulila der Community-Karten) und Rand abschneiden':
        '배경(커뮤니티 맵의 짙은 파란색과 회보라색)을 제거하고 테두리를 잘라냄',
    'Ordner öffnen':
        '폴더 열기',
    'Animiertes GIF: wird unverändert übernommen.':
        '움직이는 GIF: 그대로 사용됩니다.',
    'Wird gestartet …':
        '시작하는 중 …',
    'Version {version}':
        '버전 {version}',
    'Lade Maps …':
        '맵을 불러오는 중 …',
    'Bereite Overlay vor …':
        '오버레이를 준비하는 중 …',
    'Baue Oberfläche …':
        '인터페이스를 만드는 중 …',
    'Starte Erkennung …':
        '인식 기능을 시작하는 중 …',
    'Öffne Fenster …':
        '창을 여는 중 …',
    'Fog Scout ist bereit.':
        'Fog Scout가 준비되었습니다.',
    'Automatische Erkennung':
        '자동 인식',
    'Aufnahmen mit OBS':
        'OBS로 녹화',
    'Lobby-Meldung':
        '로비 알림',
    'Systemwerte im Spiel':
        '게임 내 시스템 값',
    '„Heute“ im Spiel':
        '게임 내 ‘오늘’',
    'Musik im Spiel':
        '게임 내 음악',
    'Spotify „Als nächstes“':
        'Spotify ‘다음 곡’',
    'YouTube-Upload':
        'YouTube 업로드',
    '{name} eingeschaltet.':
        '{name} 켜짐.',
    '{name} ausgeschaltet.':
        '{name} 꺼짐.',
    'Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.':
        '매치가 시작되면 배너에서 맵을 읽고 맵을 표시합니다. 끄기: 직접만(스캔, 맵 선택). 같은 상자가 설정 → 인식에도 있습니다.',
    'OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'OBS가 모든 라운드를 녹화합니다: 맵 배너에서 시작, 라운드 종료 시 중지. 끄기: 새 녹화와 F8 클립 없음 – 진행 중인 녹화는 평소처럼 라운드와 함께 끝납니다. 나머지는 모두 설정 → 녹화에 있습니다.',
    'Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD nicht vorne ist“ bleiben unter Einstellungen → Meldungen.':
        'DBD가 로비를 찾으면 바로 소리와 알림 창. 카운트다운 알림과 ‘DBD가 맨 앞에 없을 때만’은 설정 → 알림에 있습니다.',
    'Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.':
        '검은 여백에 CPU/GPU 온도, 부하, 메모리를 표시하는 카드. 켜면 마지막 위치에 다시 표시됩니다. 위치와 행은 오버레이 → 시스템 값에 있습니다.',
    'Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.':
        '게임 내 ‘오늘’ 카드: 라운드, 플레이 시간, 평균 처치/탈출, 시계. 위치는 오버레이 → 오늘에 있습니다.',
    'Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position und Aussehen unter Overlay → Musik.':
        '게임 내 ‘지금 재생 중’ 음악 카드(Windows 미디어 컨트롤의 제목, 아티스트, 커버). 위치와 모양은 오버레이 → 음악에 있습니다.',
    'Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → Verbindungen → Spotify.':
        '음악 카드에 Spotify의 ‘다음 곡’ 목록을 표시합니다. 클라이언트 ID와 로그인은 설정 → 연결 → Spotify에 있습니다.',
    'Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → Verbindungen → YouTube.':
        '새 클립(F8, 편집기)이 자동으로 YouTube에 올라갑니다. 끄기: 새로 대기열에 넣지 않습니다 – 이미 대기열에 있는 것은 끝까지 올라가며, 라운드는 계속 오른쪽 클릭으로 업로드할 수 있습니다. 설정 → 연결 → YouTube.',
    'Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.':
        '문제 해결 도구 표시 또는 숨기기: 라운드 종료 인식의 실시간 상태, 디버그 이미지, 화면 스캔.',
    'Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein (F1–F12, Numpad, Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne ist). Esc bricht ab, Entf schaltet den Hotkey aus.':
        '클릭하고 새 키 조합을 누르세요: Ctrl/Alt + 키, 또는 단일 키(F1–F12, 숫자 키패드, Pause, Scroll Lock, Insert, Home, End, Page Up/Down – DBD가 맨 앞에 있을 때만 작동). Esc는 취소, Delete는 단축키를 끕니다.',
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
        'DBD가 맨 앞에 있을 때만 작동합니다 – DBD 자체는 더 이상 {keys}을(를) 받지 않습니다(DBD에서 할당되지 않았나요?).',
    'Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – weniger Sprachen, weniger Verwechslungen.':
        '이 게임 언어로 된 맵 이름을 인식합니다. 플레이하는 언어만 체크하세요 – 언어가 적을수록 혼동이 줄어듭니다.',
    'Meldungen der Art „{category}“ im Log anzeigen.':
        '로그에 ‘{category}’ 메시지 표시.',
    'Karte ausblenden (die automatische Erkennung läuft weiter).':
        '맵 숨기기(자동 인식은 계속 실행됨).',
    'Karte wieder einblenden.':
        '맵을 다시 표시합니다.',
    'Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.':
        '인식 기능이 레이아웃을 확신하지 못했습니다 – 틀렸다면 여기서 전환하세요.',
    'Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II gibt es seit Patch 8.6.0 nur noch in Custom Games.':
        '이 맵의 다음 레이아웃으로 전환합니다(예: Coal Tower ↔ Coal Tower II). 패치 8.6.0부터 II 이후의 레이아웃은 사용자 지정 게임에만 있습니다.',
    'Test sofort beenden.':
        '지금 테스트를 끝냅니다.',
    'Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – an den eingestellten Stellen, auch ohne DBD. Nochmal drücken beendet den Test.':
        '오버레이가 매치에서 보여 주는 모든 것 – 맵, 시스템 값, ‘오늘’, 음악(아무것도 없으면 예시 값) – 을 DBD 없이도 제자리에 10초 동안 표시합니다. 다시 누르면 테스트가 끝납니다.',
    'Verschieben beenden.':
        '이동을 멈춥니다.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die automatische Erkennung das Banner verpasst hat.':
        '화면 전체에서 맵 또는 렐름 이름을 바로 찾습니다 – 자동 인식이 배너를 놓쳤을 때.',
    'Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon eingetragen, der Hintergrund wird automatisch entfernt.':
        '이 알 수 없는 맵의 이미지를 직접 만듭니다 – 이름과 렐름은 이미 채워져 있고 배경은 자동으로 제거됩니다.',
    'Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal zuordnen – danach wird er automatisch erkannt.':
        '읽은 이름이 기존 맵의 것인가요(예: 다른 철자)? 한 번 지정하면 이후에는 자동으로 인식됩니다.',
    'Hinweis ausblenden.':
        '이 안내를 숨깁니다.',
    'Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map anlegen. Rand und Hintergrund werden automatisch entfernt.':
        '맵에 쓸 이미지를 직접 선택합니다: 기존 이미지를 교체하거나 새 맵을 만듭니다. 테두리와 배경은 자동으로 제거됩니다.',
    'Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).':
        '위치를 ‘자동’으로 되돌립니다(울트라와이드에서는 왼쪽 검은 여백).',
    'Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.':
        '와이드 모니터에서 맵은 들어 있는 검은 여백 안에 머물며 필요하면 작아집니다. 게임 화면 가운데 위에 두면 제한이 없습니다. 게임 화면 옆에 검은 여백이 없으면(16:9, 예: 1920×1080) 여백 옵션이 회색으로 표시됩니다.',
    'Karte ausblenden, solange ein anderes Fenster (Browser, Discord …) im Vordergrund ist.':
        '다른 창(브라우저, Discord …)이 맨 앞에 있는 동안 맵을 숨깁니다.',
    'Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder tragen den Namen schon selbst.':
        '맵 위의 추가 이름 줄 – 대부분의 맵 이미지에는 이미 이름이 표시되어 있습니다.',
    'Zeit seit dem Einblenden der Karte, gross unter der Karte.':
        '맵이 나타난 후 경과 시간을 맵 아래에 크게 표시합니다.',
    'Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen Spielszenen.':
        '끄기: 맵이 어두운 사각형 위에 표시됩니다 – 밝은 게임 장면에서 읽기 쉽습니다.',
    'Liest das Map-Banner am Match-Anfang und blendet die passende Karte ein. Aus: Map nur von Hand wählen.':
        '매치가 시작될 때 맵 배너를 읽고 해당 맵을 표시합니다. 끄기: 맵을 직접만 선택합니다.',
    'Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).':
        '라운드 후 맵을 숨깁니다(결과 화면, 로비, 로딩 화면, DBD 닫힘).',
    'Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach wieder.':
        '게임에서 마우스 포인터가 보이는 동안(ESC 메뉴) 맵이 사라졌다가 그 후 다시 나타납니다.',
    'Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im Hintergrund ist.':
        'OBS처럼 창 캡처: DBD가 가려져도 배너를 인식합니다. DBD가 백그라운드에 있을 때만.',
    'Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – nur zur Fehlersuche, kostet Speicherplatz.':
        '읽은 배너와 라운드의 작은 이미지를 debug/ 폴더에 저장합니다 – 문제 해결용으로만, 디스크 공간을 차지합니다.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.':
        '화면 전체에서 맵 또는 렐름 이름을 바로 찾습니다.',
    'Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die Zwischenablage – zum Weitergeben bei Problemen.':
        '기술 정보(창, 오버레이, 최근 라운드 종료 검사)를 클립보드에 복사합니다 – 문제가 생겼을 때 전달용.',
    'Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).':
        '모든 AWS 지역까지의 핑을 측정합니다(Amazon GameLift의 UDP 비컨).',
    'Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei ein (fragt nach Administratorrechten).':
        '선택한 지역만 허용합니다 – 나머지는 Windows hosts 파일에 추가됩니다(관리자 권한 요청).',
    'Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder erlaubt.':
        'hosts 파일에서 프로그램의 항목을 제거합니다 – 모든 지역이 다시 허용됩니다.',
    'Log-Anzeige leeren (die Log-Datei bleibt).':
        '로그 보기를 지웁니다(로그 파일은 유지).',
    'Öffnet fogscout.log mit allen Details.':
        '모든 세부 정보가 담긴 fogscout.log를 엽니다.',
    'Dunkle oder helle Darstellung des Steuerfensters.':
        '제어 창의 어두운 또는 밝은 모양.',
    'Alle Hotkeys auf die Voreinstellung zurücksetzen.':
        '모든 단축키를 기본값으로 되돌립니다.',
    'Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.':
        '최소화하면 창이 알림 영역에 숨겨집니다. 아이콘을 더블 클릭하면 다시 나타납니다.',
    'Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie überschrieben.':
        '바로 가기로 시작할 때 GitHub에서 최신 버전을 가져옵니다. 직접 수정한 내용은 절대 덮어쓰지 않습니다.',
    'Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt gemeldet).':
        '직접 지정한 맵을 모두 삭제합니다(이름은 다시 알 수 없음으로 보고됨).',
    'Öffnet den Ordner mit den mitgelieferten Kartenbildern.':
        '기본 제공 맵 이미지가 있는 폴더를 엽니다.',
    'PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.':
        'PNG, JPG, WebP 또는 GIF를 선택하세요 – 예를 들어 배경이 있는 원본.',
    'Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses Layouts). Löschen stellt das Original wieder her.':
        '내 이미지가 이 맵(또는 이 레이아웃)의 기본 제공 이미지를 대체합니다. 삭제하면 원본이 복원됩니다.',
    'Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist wie im Map-Banner.':
        '새 맵을 만듭니다. 이름을 맵 배너와 같게 쓰면 인식됩니다.',
    'Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.':
        '내 맵 이미지가 있는 user_maps 폴더를 엽니다.',
    'Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.':
        '선택한 맵의 내 이미지를 삭제합니다 – 기본 제공 이미지가 다시 사용됩니다.',
    'Bild umwandeln und speichern; die Karte wird sofort angezeigt.':
        '이미지를 변환하고 저장합니다. 맵이 바로 표시됩니다.',
    'Schliessen, ohne etwas zu ändern.':
        '아무것도 바꾸지 않고 닫습니다.',
    'Macht Dunkelblau (#282a42) und Graulila (#535781) der Community-Karten transparent, schneidet den gleichfarbigen Rand ab und bringt das Bild auf 1280 px Höhe.':
        '커뮤니티 맵의 짙은 파란색(#282a42)과 회보라색(#535781)을 투명하게 하고, 같은 색의 테두리를 잘라내고, 이미지를 높이 1280px로 조정합니다.',
    '? unsicher – {keys} = falsch':
        '? 불확실 – {keys} = 틀림',
    'Falsch erkannt':
        '잘못된 맵',
    'Stimmt':
        '맞음',
    'Unsicher erkannt: {map} (gelesen „{name}“)':
        '불확실한 인식: {map}(‘{name}’ 읽음)',
    'Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder „Falsch erkannt“.':
        '불확실한 인식: {map} – ‘{name}’ 읽음, 일치도 {fit}. 틀렸다면: {keys} 또는 ‘잘못된 맵’.',
    '{map} bestätigt.':
        '{map} 확인됨.',
    'Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet.':
        '버릴 것이 없습니다: 자동 인식된 맵이 표시되어 있지 않습니다.',
    'Verworfen: {map} – die Runde wird nicht gezählt.':
        '버림: {map} – 이 라운드는 집계되지 않습니다.',
    'Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).':
        '인식된 맵이 틀렸습니다: 맵을 숨기고 타이머를 초기화하며 라운드는 집계되지 않습니다. 게임에서 단축키(기본 Ctrl+Alt+X)로도 가능합니다.',
    'Die Map stimmt – Hinweis „unsicher“ ausblenden.':
        '맵이 맞습니다 – ‘불확실’ 표시를 숨깁니다.',
    'als falsch verworfen':
        '틀린 것으로 버림',
    'Ping {ms} ms':
        '핑 {ms}ms',
    'Ø Kills':
        '평균 처치',
    '4K':
        '4K',
    'Entkommen':
        '탈출',
    'entkommen':
        '탈출',
    'tot':
        '사망',
    'aufgegeben':
        '포기',
    'verlassen':
        '나감',
    'Stats-Seite öffnen, wenn DBD beendet wird':
        'DBD를 닫으면 통계 페이지 열기',
    'Stats-Seite öffnen':
        '통계 페이지 열기',
    '⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden („Diagnose kopieren“).':
        '⚠ 통계 페이지의 알 수 없는 상태: {list} – 집계되지 않음. 알려 주세요(‘진단 정보 복사’).',
    '⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die letzten 30. Seite öfter öffnen.':
        '⚠ 빈틈: {start}에서 {end} 사이의 매치가 빠졌을 수 있습니다 – 페이지는 최근 30개만 보여 줍니다. 페이지를 더 자주 여세요.',
    '⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.':
        '⚠ 인식과 다른 맵 {n}회, 마지막 {when}: 인식 {ours}, 페이지 {theirs}.',
    "⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf „Skript installieren“ klicken und in Tampermonkey bestätigen.":
        "⚠ 유저스크립트가 오래되었습니다(버전 {old}, 최신 {new}) – ‘브라우저에서 설정’에서 ‘스크립트 설치’를 클릭하고 Tampermonkey에서 확인하세요.",
    'Stats-Seite konnte nicht geöffnet werden: {error}':
        '통계 페이지를 열 수 없습니다: {error}',
    'DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches.':
        'DBD 닫힘 – 통계 페이지를 열었습니다. 유저스크립트가 매치를 저장합니다.',
    'Userscript nicht gefunden: {error}':
        '유저스크립트를 찾을 수 없습니다: {error}',
    'Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen (Strg+A, Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.':
        '유저스크립트를 클립보드에 복사했습니다. Tampermonkey에서: ‘새 스크립트 만들기’ → 모두 교체(Ctrl+A, Ctrl+V) → 저장. 그다음 stats.deadbydaylight.com을 열고 로그인하세요.',
    'Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.':
        '공식 매치 데이터: 매치 {n}개 읽음, 새 매치 {new}개 – 파일 삭제됨.',
    'Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite zeigt nur die letzten 30).':
        '공식 매치 데이터: {start}에서 {end} 사이의 매치가 빠졌을 수 있습니다(페이지는 최근 30개만 보여 줌).',
    '{name} gelesen, aber nicht gelöscht: {error}':
        '{name}을(를) 읽었지만 삭제하지 못했습니다: {error}',
    '{name} ist keine Match-Datei von Fog Scout – bleibt liegen.':
        '{name}은(는) Fog Scout 매치 파일이 아닙니다 – 그대로 둡니다.',
    'Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. Bitte melden.':
        '통계 페이지의 알 수 없는 상태: ‘{status}’ – 처치/탈출에 집계되지 않습니다. 알려 주세요.',
    'Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie während DBD läuft.':
        '라운드를 한 번 이상 한 후 DBD를 닫으면 프로그램이 브라우저에서 stats.deadbydaylight.com을 엽니다. 유저스크립트가 최근 30개 매치를 저장하고, 프로그램이 이를 읽은 후 파일을 삭제합니다. DBD 실행 중에는 절대 열지 않습니다.',
    'Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, alles ersetzen und speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – keine Konto- oder Login-Daten – und schickt nichts irgendwohin.':
        '유저스크립트를 클립보드에 복사합니다. Tampermonkey에서 ‘새 스크립트 만들기’, 모두 교체하고 저장하세요. 페이지가 직접 불러오는 매치 목록만 읽으며 – 계정이나 로그인 데이터는 읽지 않음 – 어디에도 아무것도 보내지 않습니다.',
    'Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches gleich danach an.':
        '지금 stats.deadbydaylight.com을 엽니다. 유저스크립트가 설치되어 있으면 매치가 바로 들어옵니다.',
    'Vom Programm erkannt: {seen} von {n} ({share})':
        '프로그램이 인식함: {n}개 중 {seen}개({share})',
    'Nicht erkannt (oder das Programm lief nicht): {list}':
        '인식하지 못함(또는 프로그램이 실행 중이 아니었음): {list}',
    'Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = später)':
        '라운드 종료 인식: 페이지의 종료 시각 대비 중앙값 {off}({n}라운드, + = 더 늦음)',
    '{n} Mio.':
        '{n}M',
    'Ø BP':
        '평균 BP',
    '{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.':
        '매치 {n}개가 라운드와 겹칩니다. 라운드만 집계합니다.',
    '✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '✓ 라운드 종료를 {n}회 인식하지 못했지만 통계 페이지의 길이로 집계했습니다.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, Escapes und Bloodpoints laut stats.deadbydaylight.com, sobald eine Runde dort zugeordnet ist.':
        '맵 배너부터 라운드 종료까지의 라운드(1분 이상), 로컬에만 저장됩니다. 처치, 탈출, 블러드포인트는 라운드가 stats.deadbydaylight.com의 매치와 연결되면 그곳에서 가져옵니다.',
    '{n}× Abandon':
        '포기 {n}회',
    'Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer wählen, „Zuordnen“ – gilt auch rückwirkend.':
        '의상이나 새 살인마가 자체 이름으로 표시되나요? 행을 선택하고 살인마를 고른 후 ‘지정’ – 지난 라운드에도 적용됩니다.',
    'Abgleich mit der Stats-Seite':
        '통계 페이지와 비교',
    'Noch keine offiziellen Daten.':
        '아직 공식 데이터가 없습니다.',
    'sofort':
        '즉시',
    'HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.':
        'HWiNFO가 실행 중이 아닙니다: CPU 온도, CPU 전력, FPS가 없습니다.',
    'Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in dieser Runde.':
        '시스템 값: HWiNFO가 실행 중이 아닙니다 – 이번 라운드에는 CPU 온도, CPU 전력, FPS가 없습니다.',
    'Vorwoche {value}':
        '지난주 {value}',
    '{n} Pkt.':
        '{n}점',
    'Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.':
        '월요일부터 지금까지를 지난주(월–일)와 비교합니다. 사용자 지정 게임과 파밍은 집계되지 않습니다.',
    'Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).':
        '백업: {files}을(를) {folder}/에 복사했습니다(최근 사본 {n}개 보관).',
    '{n} Dateien, zuletzt {day}':
        '파일 {n}개, 최신 {day}',
    '1 Datei, zuletzt {day}':
        '파일 1개, 최신 {day}',
    'behalten (nie aufgeräumt)':
        '보관됨(정리되지 않음)',
    'wartet auf den YouTube-Upload':
        'YouTube 업로드 대기 중',
    'auf YouTube':
        'YouTube에 있음',
    'Karte im Spiel':
        '게임 내 맵',
    'OBS läuft nicht, oder sein WebSocket-Server ist aus':
        'OBS가 실행 중이 아니거나 WebSocket 서버가 꺼져 있습니다',
    'OBS antwortet nicht':
        'OBS가 응답하지 않습니다',
    'OBS hat die Verbindung getrennt':
        'OBS가 연결을 닫았습니다',
    'noch keine':
        '아직 없음',
    'Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}':
        'rounds.jsonl과 official.jsonl을 매일 {folder}/에 복사합니다(변경이 있을 때만, 파일마다 최근 사본 {n}개, ‘모든 라운드 삭제’ 전에 하나 더): {state}',
    'Verstanden':
        '확인',
    'Offizielle Match-Daten':
        '공식 매치 데이터',
    "1. Tampermonkey im Browser installieren (Chrome/Edge: in den Details der Erweiterung „Allow User Scripts“ einschalten).\n2. „Skript installieren“ klicken und in Tampermonkey bestätigen. Oder „Skript kopieren“ und dort als neues Skript einfügen und speichern.\n3. Auf stats.deadbydaylight.com anmelden.\nBeim Öffnen der Seite kommen neue Matches von selbst dazu (die letzten 30).":
        "1. 브라우저에 Tampermonkey를 설치합니다(Chrome/Edge: 확장 프로그램 세부정보에서 ‘Allow User Scripts’ 켜기).\n2. ‘스크립트 설치’를 클릭하고 Tampermonkey에서 확인합니다. 또는 ‘스크립트 복사’를 누르고 그곳에 새 스크립트로 붙여 넣어 저장합니다.\n3. stats.deadbydaylight.com에 로그인합니다.\n페이지를 열면 새 매치(최근 30개)가 자동으로 추가됩니다.",
    'Alle Matches neu speichern':
        '모든 매치 다시 저장',
    'Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn keines neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.':
        '새 매치가 없어도 유저스크립트가 최근 30개 매치를 한 번 더 저장하도록 통계 페이지를 엽니다 – 새로 설치한 후나 파일을 잃어버렸을 때.',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "브라우저에서 통계 페이지가 열립니다. 유저스크립트(버전 {n} 이상)는 새 매치가 없어도 최근 30개 매치를 한 번 더 저장하고, 프로그램이 바로 가져옵니다 – 이미 아는 매치는 한 번만 집계됩니다. 파일이 오지 않으면: 브라우저 콘솔(F12)에서 스크립트가 실행되는지 알 수 있습니다. 이전 유저스크립트: 먼저 ‘스크립트 설치’를 클릭하세요.",
    'Verlauf':
        '추세',
    'Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer Säule zeigt Wert und Anzahl der Runden.':
        '통계 페이지의 매치와 연결된 라운드만. 막대에 마우스를 올리면 값과 라운드 수가 표시됩니다.',
    'Killer – Ø Kills {per}':
        '살인마 – 평균 처치 {per}',
    'Survivor – entkommen {per}':
        '생존자 – 탈출 {per}',
    'pro Stunde':
        '시간당',
    'pro Tag':
        '일별',
    'pro Woche':
        '주별',
    'KW {n}':
        '{n}주',
    '{when}: Ø {kills} Kills · {n} Runden':
        '{when}: 평균 {kills}처치 · {n}라운드',
    '{when}: {share} entkommen · {n} Runden':
        '{when}: {share} 탈출 · {n}라운드',
    'Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.':
        '이 선택에는 공식 데이터가 있는 살인마 라운드가 없습니다.',
    'Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.':
        '이 선택에는 공식 데이터가 있는 생존자 라운드가 없습니다.',
    'Ø {kills} Kills':
        '평균 {kills}처치',
    '{share} entkommen':
        '{share} 탈출',
    'Meldung, wenn Match-Daten eingelesen und gelöscht wurden':
        '매치 데이터를 읽고 삭제하면 알림',
    'Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange DBD im Vordergrund ist. Im Log steht es immer.':
        '매치를 몇 개 읽었는지와 파일이 삭제되었음을 오른쪽 아래에 잠깐 표시합니다 – DBD가 맨 앞에 있을 때는 표시하지 않습니다. 로그에는 항상 기록됩니다.',
    '{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.':
        '매치 {n}개를 읽었고 그중 {new}개가 새 매치입니다. 파일이 삭제되었습니다.',
    '{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.':
        '{name}을(를) 읽었지만 삭제할 수 없습니다 – 자세한 내용은 로그에 있습니다.',
    'Links oben (über der Karte)':
        '왼쪽 위(맵 위)',
    'Rechts oben':
        '오른쪽 위',
    'GPU: {name}':
        'GPU: {name}',
    'GPU: keine NVIDIA-Karte gefunden':
        'GPU: NVIDIA 카드를 찾을 수 없음',
    'CPU-Temperatur: aus HWiNFO':
        'CPU 온도: HWiNFO에서',
    'Systemwerte (CPU/GPU-Temperatur, Auslastung, VRAM, RAM)':
        '시스템 값(CPU/GPU 온도, 부하, VRAM, RAM)',
    'nach Map':
        '맵별',
    'nach Killer':
        '살인마별',
    'GPU Ø °C':
        'GPU 평균 °C',
    'GPU max':
        'GPU 최대',
    'CPU Ø °C':
        'CPU 평균 °C',
    'CPU max':
        'CPU 최대',
    'GPU Ø Last':
        'GPU 평균 부하',
    'Ø Watt':
        '평균 와트',
    'Noch keine Systemwerte in dieser Auswahl (Tab Overlay → Systemwerte einschalten).':
        '이 선택에는 아직 시스템 값이 없습니다(오버레이 탭 → 시스템 값 켜기).',
    'GPU DROSSELT (TEMP.)':
        'GPU 스로틀링(온도)',
    'GPU DROSSELT (HW)':
        'GPU 스로틀링(HW)',
    'Hotspot max {v} °C':
        '핫스팟 최대 {v}°C',
    'Hotspot max':
        '핫스팟 최대',
    'GPU-Temperatur – Ø {per}':
        'GPU 온도 – 평균 {per}',
    'Noch keine GPU-Temperaturen in dieser Auswahl.':
        '이 선택에는 아직 GPU 온도가 없습니다.',
    '{when}: Ø {avg} °C · max {max} °C · {n} Runden':
        '{when}: 평균 {avg}°C · 최대 {max}°C · {n}라운드',
    'Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief (nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen HWiNFO.':
        '시스템 값 표시가 켜져 있던 라운드만 포함합니다. 스로틀링: 열이나 하드웨어 때문에 GPU가 느려진 시간(초, NVIDIA만). ‘–’: 기록 없음 – CPU 온도와 FPS에는 HWiNFO가 필요합니다.',
    'Eigene Position (mit der Maus verschieben)':
        '사용자 지정 위치(마우스로 끌기)',
    'SYSTEMWERTE':
        '시스템 값',
    'Direkt über der Karte (wandert mit)':
        '맵 바로 위(맵과 함께 이동)',
    'Schriftgrösse':
        '글꼴 크기',
    'Übersicht':
        '개요',
    'Aktuelle Map':
        '현재 맵',
    'Rundenzeit':
        '라운드 시간',
    'läuft':
        '진행 중',
    'letzte Runde':
        '마지막 라운드',
    '4K: {n} von {total}':
        '4K: {total}회 중 {n}회',
    '{n} Survivor-Runden':
        '생존자 라운드 {n}회',
    '{n} normal':
        '일반 {n}회',
    '{n} Farming-Runden · Ø {bp} BP':
        '파밍 라운드 {n}회 · 평균 {bp} BP',
    'Spielzeit heute: {time}':
        '오늘 플레이: {time}',
    'Systemwerte sind aus (Tab Overlay → Systemwerte).':
        '시스템 값이 꺼져 있습니다(오버레이 탭 → 시스템 값).',
    'Systemwerte gibt es nur unter Windows.':
        '시스템 값은 Windows에서만 사용할 수 있습니다.',
    'Erscheinen, sobald DBD läuft.':
        'DBD가 실행되면 바로 표시됩니다.',
    'OK':
        '확인',
    '4 Kills · leer = weniger als {n} Runden':
        '4킬 · 비어 있음 = {n}라운드 미만',
    'Killer × Map – Ø Kills laut Stats-Seite':
        '살인마 × 맵 – 통계 페이지 기준 평균 처치',
    'Maps – am häufigsten gespielt':
        '맵 – 가장 많이 플레이함',
    'Median {time}':
        '중앙값 {time}',
    'Noch keine Killer-Runde mit Ergebnis von der Stats-Seite.':
        '아직 통계 페이지 결과가 있는 살인마 라운드가 없습니다.',
    '{map} · {killer}: Ø {kills} Kills ({n} Runden)':
        '{map} · {killer}: 평균 {kills}처치({n}라운드)',
    '{n} Matches':
        '매치 {n}개',
    '{time} gespielt':
        '{time} 플레이',
    'Ø Bloodpoints':
        '평균 블러드포인트',
    'Ø Rundendauer':
        '평균 라운드 길이',
    'Anzeigen':
        '표시',
    'Kartenbild nicht lesbar: {error}':
        '맵 이미지를 읽을 수 없습니다: {error}',
    'Keine Map gewählt':
        '선택한 맵 없음',
    'Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match wieder.':
        '선택한 맵을 지금 오버레이에 표시합니다 – 다음 매치에서 다시 인식 기능이 맡습니다.',
    'Ziehen, um den Kasten zu verschieben':
        '끌어서 이 상자 이동',
    'Anordnung zurücksetzen':
        '배치 초기화',
    'Die Kästen der Seiten lassen sich am Griff rechts im Titel verschieben.':
        '페이지의 상자는 제목 오른쪽의 손잡이로 옮길 수 있습니다.',
    'Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die Navigation links wieder in die ursprüngliche Reihenfolge.':
        '모든 페이지의 상자, 탭 행(통계, 오버레이), 왼쪽 탐색을 원래 순서로 되돌립니다.',
    'Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der du Dead by Daylight spielst (mehrere gehen).':
        '매치가 시작되면 프로그램이 이미지에서 맵 이름을 읽습니다. Dead by Daylight를 플레이하는 언어를 체크하세요(여러 개도 됩니다).',
    'Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.':
        '매치가 시작되면 맵이 자동으로 나타나고 라운드 후에 사라집니다. ‘자동’은 게임 화면 옆 검은 여백(울트라와이드) 또는 DBD 창 옆에 표시합니다.',
    'Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle Tasten findest du später unter Einstellungen.':
        '가장 중요한 키 – 클릭해서 바꾼 다음 새 조합을 누르세요. 모든 키는 나중에 설정에 있습니다.',
    'Einrichtung starten':
        '설정 시작',
    'Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position und die wichtigsten Tasten.':
        '처음 시작할 때의 설정을 다시 엽니다: 게임 언어, 오버레이 위치, 가장 중요한 키.',
    'Suchen (Strg+F)':
        '검색(Ctrl+F)',
    'Strg+F':
        'Ctrl+F',
    'Suchen: Einstellung, Seite, Map, Aktion, Runde …':
        '검색: 설정, 페이지, 맵, 동작, 라운드 …',
    'Pfeiltasten wählen · Enter öffnen · Strg+Enter im Spiel bzw. die Aufnahme · Esc schliesst':
        '화살표 키로 선택 · Enter로 열기 · Ctrl+Enter로 게임 또는 녹화에서 열기 · Esc로 닫기',
    'Aktionen':
        '동작',
    'Seiten':
        '페이지',
    'Vorschlag von {ki}':
        '{ki} 제안',
    'Enter':
        'Enter',
    'Strg+Enter':
        'Ctrl+Enter',
    '{ki} fragen: „{q}“':
        '{ki}에게 묻기: ‘{q}’',
    'Schickt nur die Frage und die Namen der Einstellungen an {ki}':
        '질문과 설정 이름만 {ki}에게 보냅니다',
    '{ki} denkt nach …':
        '{ki}가 생각하는 중 …',
    '{ki} hat nichts Passendes gefunden.':
        '{ki}가 맞는 것을 찾지 못했습니다.',
    '{ki} hat die Frage abgelehnt.':
        '{ki}가 질문을 거절했습니다.',
    '{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen.':
        '{ki}: 답변이 중간에 잘렸습니다 – 질문을 더 좁혀서 다시 시도하세요.',
    '{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen.':
        '{ki}가 지금 과부하 상태입니다 – 몇 분 후에 다시 시도하세요.',
    '{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht unterstützt.':
        '{ki}가 요청을 받지 않았습니다 – 너무 크거나 선택한 모델이 지원하지 않습니다.',
    'Annahmen':
        '가정',
    'Anzahl':
        '횟수',
    'Anzahl = {what}':
        '횟수 = {what}',
    'Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).':
        '살인마가 발전기에서 충전량 {lost}을(를) 빼앗습니다(퇴행 이벤트: {events}).',
    'Diminishing Returns anwenden':
        '효과 감쇠 적용',
    'Ein Generator, Survivor 1 allein':
        '발전기 1대, 생존자 1 혼자',
    'Ein Generator, {n} Survivor':
        '발전기 1대, 생존자 {n}명',
    'Fünf Generatoren, alle zusammen':
        '발전기 5대, 모두 함께',
    'Fünf Generatoren, jeder allein':
        '발전기 5대, 각자 따로',
    'Killer kommt bei':
        '살인마가 오는 진행도',
    'Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).':
        '효과 감쇠 적용: {on} · 미적용: {off}(발전기 1대, 전원, 살인마 없음).',
    'Rechner':
        '계산기',
    'Situation':
        '상황',
    'Survivor {n}':
        '생존자 {n}',
    'S{n}: {v} c/s':
        'S{n}: {v} c/s',
    'Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}':
        '기술 검사 실패 시 손실(발전기 대비 비율): {odds}',
    'Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}':
        '대성공 기술 검사 시 증가(발전기 대비 비율, 평균): {odds}',
    'Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}':
        '기술 검사 성공마다 추가 증가(발전기 대비 비율, 평균): {odds}',
    'Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}':
        '초당 기술 검사 확률(선택한 기술 포함): {odds}',
    'Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}':
        '발전기 수리 속도(초당 충전량, 기본값 1): {speeds}',
    'Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach jedem Patch zu prüfen. Nicht berechnet: {names}.':
        '수치는 Dead by Daylight Wiki(deadbydaylight.wiki.gg, {date} 기준)에서 가져왔으며 패치마다 확인해야 합니다. 계산하지 않음: {names}.',
    'mit Killer':
        '살인마 있음',
    'ohne Killer':
        '살인마 없음',
    'verletzte, sterbende oder aufgehängte Survivor':
        '부상·빈사·갈고리에 걸린 생존자',
    'Tokens (Haken an anderen als der Obsession)':
        '토큰(집착 대상이 아닌 생존자를 건 횟수)',
    'neu entzündete Totems':
        '다시 불붙인 토템',
    '1 = die Survivor sind im Terrorradius':
        '1 = 생존자가 공포 범위 안에 있음',
    'Kicks mit aktivem Perk (20 % statt 5 %)':
        '퍽 발동 중 걷어차기(5 % 대신 20 %)',
    'Haken, die diesen Generator treffen':
        '이 발전기에 적용되는 갈고리 횟수',
    'Downs per Basisangriff in 32 m um diesen Generator':
        '이 발전기 32 m 안에서 기본 공격으로 쓰러뜨린 횟수',
    'Downs, während dieser Generator markiert ist':
        '이 발전기가 표시된 동안 쓰러뜨린 횟수',
    'Einsätze auf diesen Generator':
        '이 발전기에 사용한 횟수',
    'Tokens beim ersten Kick':
        '첫 걷어차기 때의 토큰',
    'so oft wird dieser Generator blockiert':
        '이 발전기가 봉쇄되는 횟수',
    'erste Haken (1–3)':
        '첫 갈고리(1–3)',
    '1 = dieser Generator ist am Start blockiert':
        '1 = 이 발전기는 시작할 때 봉쇄됨',
    'An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. Aus: alle Boni zählen voll – zum Vergleich.':
        '켜짐(9.6.0 패치 이후 게임과 동일): 여러 속도 보너스 중 가장 큰 것은 전부, 두 번째는 절반, 세 번째는 4분의 1, 네 번째는 8분의 1만 적용됩니다. 꺼짐: 모든 보너스를 전부 적용(비교용).',
    'Eingerechnet: {what}.':
        '반영됨: {what}.',
    'Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln.':
        '걷어차기 횟수와 살인마 퍽별 횟수는 발전기마다 따로 적용됩니다.',
    '+{p} % Tempo':
        '속도 +{p} %',
    '+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert':
        '다른 생존자가 한 명 이상 함께 수리할 때 속도 +{p} %',
    '+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort':
        '발전기에 있는 다른 생존자 한 명당 속도 +{p} %(최대 {max} %), 그곳의 모두에게 적용',
    '+{p} % Tempo für alle am Generator; er regressiert halb so schnell':
        '발전기에 있는 모두의 속도 +{p} %; 퇴행 속도는 절반',
    '+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator':
        '발전기를 함께 완료한 뒤 {s}초 동안 모두의 속도 +{p} %',
    'jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)':
        '대성공 기술 검사가 연속될 때마다 보너스 {p} % 증가(최대 {n} 토큰)',
    'Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        '기술 검사가 더 자주 발생: 초당 확률 +{p} 퍼센트포인트',
    'Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde':
        '발전기에 있는 모두의 기술 검사가 더 자주 발생: 초당 확률 +{p} 퍼센트포인트',
    'Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        '생존자의 기술 검사가 더 자주 발생: 초당 확률 +{p} 퍼센트포인트',
    'ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr':
        '기술 검사 실패 시 생존자가 잃는 진행도가 {p} % 증가',
    'ein verfehlter Skill Check kostet {p} % Fortschritt mehr':
        '기술 검사 실패 시 진행도를 {p} % 더 잃음',
    'jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)':
        '다른 생존자의 기술 검사 성공마다 평균 +{p} % 진행도(d20)',
    'ein verfehlter Skill Check kostet {p} % weniger Fortschritt':
        '기술 검사 실패 시 진행도를 {p} % 덜 잃음',
    '+{p} Prozentpunkte Skill-Check-Chance je Token':
        '토큰당 기술 검사 확률 +{p}%p',
    'jeder Generator braucht {v} Ladungen weniger':
        '모든 발전기의 필요 충전량 {v} 감소',
    'ein Generator braucht {v} Ladungen weniger':
        '발전기 한 대의 필요 충전량 {v} 감소',
    '−{p} % Tempo je Anzahl (höchstens {max} %)':
        '횟수당 속도 −{p} %(최대 {max} %)',
    '−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)':
        '첫 번째에 속도 −{first} %, 이후 하나당 −{p} %(최대 {max} %)',
    'ein Kick nimmt {total} % statt {base} %':
        '걷어차기 한 번에 {base} % 대신 {total} % 감소',
    'ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %':
        '걷어차기 한 번에 {p} % 추가 감소; 퇴행 속도가 {s}초 동안 {a} %에서 {b} %로 상승',
    'Regression mit {p} % für {s} s nach dem Kick':
        '걷어찬 뒤 {s}초 동안 퇴행 속도 {p} %',
    'Regression mit {p} %, solange niemand repariert':
        '아무도 수리하지 않는 동안 퇴행 속도 {p} %',
    'nimmt dem Generator sofort {p} %':
        '발전기에서 즉시 {p} % 감소',
    'der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token':
        '첫 걷어차기는 토큰당 {p} % 추가 감소, 토큰당 {s}초 봉쇄',
    'blockiert den Generator {s} s':
        '발전기를 {s}초 봉쇄',
    '{p} % bei {n}':
        '{n}일 때 {p} %',
    '+{p} % Tempo, bis {n} Ladungen übertragen sind':
        '충전량 {n}을(를) 옮길 때까지 속도 +{p} %',
    'Noch kein Perk gewählt.':
        '아직 선택한 퍽이 없습니다.',
    'Was die gewählten Perks tun':
        '선택한 퍽의 효과',
    'Rechner zurücksetzen':
        '계산기 초기화',
    'Leert alle Builds und setzt die Annahmen auf die Startwerte.':
        '모든 빌드를 비우고 가정을 처음 값으로 되돌립니다.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.':
        '맵 배너부터 라운드 종료까지의 라운드(1분 이상), 이 PC에만 저장됩니다.',
    ' für Survivor {n}':
        ' (생존자 {n})',
    'Andere heilen':
        '다른 생존자 치료',
    'Aufheben und Ablegen':
        '들쳐업기와 내려놓기',
    'Aufhängen':
        '갈고리에 걸기',
    'Aufschlüsselung':
        '세부 내역',
    'Ausgangstor öffnen':
        '탈출구 열기',
    'Bedingung':
        '조건',
    'Befreien':
        '갈고리에서 구출',
    'Bester nächster Perk':
        '다음으로 가장 좋은 퍽',
    'Bewegung (Haste, Hindered)':
        '이동(Haste, Hindered)',
    'Build A':
        '빌드 A',
    'Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt ist (− = jetzt schneller bzw. kürzer).':
        '빌드 A를 저장했습니다. "빌드 A"와 "차이" 열이 현재 선택과 나란히 보여 줍니다(− = 지금이 더 빠르거나 짧음).',
    'Ducken':
        '웅크려 이동',
    'Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder weitere am selben Generator kostet alle 15 % Tempo.':
        '발전기 한 대에는 충전량 90이 필요하고 생존자 한 명이 초당 1을 채웁니다. 같은 발전기에 한 명이 늘 때마다 모두의 속도가 15 % 줄어듭니다.',
    'Erholen am Boden (bis 95 %)':
        '쓰러진 상태 회복(95 %까지)',
    'Fenster, langsam':
        '창틀, 느리게',
    'Fenster, mittel':
        '창틀, 중간',
    'Fenster, schnell':
        '창틀, 빠르게',
    'Fenster-Vault':
        '창틀 넘기',
    'Gehen':
        '걷기',
    'Generator beschädigen':
        '발전기 손상',
    'Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – gerechnet wird wie bei Aktionen (Annahme).':
        '속도 단위는 m/s입니다. Haste와 Hindered가 함께 있을 때의 공식은 위키에 없어 행동과 같은 규칙으로 계산합니다(가정).',
    'Grundwert':
        '기본값',
    'Haken (Befreien, Sabotieren)':
        '갈고리(구출, 파괴)',
    'Haken sabotieren':
        '갈고리 파괴',
    'Heilen und Erholen':
        '치료와 회복',
    'Hex-Totem segnen':
        'Hex 토템 축복',
    'Item':
        '아이템',
    'Killer mit 3,85 m/s':
        '3.85 m/s 살인마',
    'Killer mit 4,4 m/s':
        '4.4 m/s 살인마',
    'Killer mit 4,6 m/s':
        '4.6 m/s 살인마',
    'Killer: Aktionen':
        '살인마: 행동',
    'Killer: Bewegung':
        '살인마: 이동',
    'Killer: Erholung nach Angriffen':
        '살인마: 공격 후 회복',
    'Kriechen':
        '기어가기',
    'Tokens des Perks':
        '퍽의 토큰',
    'Mit Diminishing Returns: {on} · ohne: {off} ({what}).':
        '효과 감쇠 적용: {on} · 미적용: {off}({what}).',
    'Nach einem Fehlschlag':
        '공격이 빗나간 뒤',
    'Nach einem Treffer':
        '공격이 맞은 뒤',
    'Nennwert':
        '표기값',
    'Noch kein Perk gewählt, der in diesem Bereich wirkt.':
        '이 분야에 적용되는 퍽을 아직 선택하지 않았습니다.',
    'Palette oder Wand zerstören':
        '판자 또는 벽 부수기',
    'Palette, langsam':
        '판자, 느리게',
    'Palette, schnell':
        '판자, 빠르게',
    'Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.':
        '퍽 그림: 데이터 폴더의 "{folder}" 폴더에 넣은 그림(PNG 또는 WebP, 퍽 이름으로 된 파일)은 다음 실행 후 선택 목록에 표시됩니다.',
    'Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen':
        '퍽을 조합해 효과 감쇠 후의 효과를 계산',
    'Quelle':
        '출처',
    'Rennen':
        '달리기',
    'Reparieren (Generatoren)':
        '수리(발전기)',
    'Sich selbst heilen (Med-Kit)':
        '자가 치료(구급상자)',
    'Spind durchsuchen':
        '캐비닛 수색',
    'Sterbende aufheben':
        '쓰러진 생존자 일으키기',
    'Survivor im Team':
        '팀의 생존자 수',
    'Tempo {p} %':
        '속도 {p} %',
    'Tore mit Strom':
        '탈출구 전력 공급',
    'Totem reinigen':
        '토템 정화',
    'Totem segnen':
        '토템 축복',
    'Totems, Truhen, Tore':
        '토템, 상자, 탈출구',
    'Tragen':
        '들쳐업은 상태',
    'Truhe öffnen':
        '상자 열기',
    'Unterschied':
        '차이',
    'Vaults (Fenster, Paletten)':
        '넘기(창틀, 판자)',
    'Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.':
        '빌드 A를 지웁니다. 표에는 다시 현재 선택만 표시됩니다.',
    'Vergleich beenden':
        '비교 끝내기',
    'Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch 9.6.0). Boni werden addiert, Mali multipliziert.':
        '같은 대상에 대한 여러 보너스(또는 페널티) 가운데 가장 큰 것은 전부, 두 번째는 절반, 세 번째는 25 %, 네 번째는 12.5 %, 그 이후는 각각 5 %만 적용됩니다(패치 9.6.0부터). 보너스는 더하고 페널티는 곱합니다.',
    'Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da.':
        '행동별 시간입니다. 위키에 기본값이 없으면 속도만 표시합니다.',
    'alle':
        '전부',
    'die Hälfte':
        '절반',
    'ein Generator, alle zusammen: {a} → {b}':
        '발전기 1대, 전원 함께: {a} → {b}',
    'eine':
        '1개',
    'gesund':
        '건강',
    'höchstens {p}':
        '최대 {p}',
    'im Boon-Bereich':
        'Boon 범위 안',
    'im Terrorradius':
        '공포 범위 안',
    'in Reichweite':
        '범위 안',
    'mit der Obsession':
        '집착 대상과',
    'nach Auslösung':
        '발동 후',
    'nach einer Befreiung':
        '구출 후',
    'solange das Hex-Totem steht':
        'Hex 토템이 남아 있는 동안',
    'verletzt':
        '부상',
    'wirkt mit':
        '실제 적용',
    'zu {k}. am Generator: ×{c}':
        '발전기에 {k}명: ×{c}',
    'zählt zu':
        '적용 비율',
    '{n} Hakenstufen':
        '갈고리 단계 {n}',
    '{n} Survivor am Leben':
        '생존자 {n}명 생존',
    '{n} verletzt, sterbend oder am Haken':
        '부상·빈사·갈고리 {n}명',
    '{n} Tokens':
        '토큰 {n}개',
    '{side}: kein freier Platz im Build.':
        '{side}: 빌드에 빈 자리가 없습니다.',
    '{side}: kein weiterer Perk ändert hier etwas.':
        '{side}: 여기서 변화를 주는 다른 퍽이 없습니다.',
    '{s} s lang':
        '{s}초 동안',
    'Tempo (relativ)':
        '상대 속도',
    '+{n} Ladungen im Werkzeugkasten':
        '공구 상자 충전량 +{n}',
    '+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)':
        '공구 상자 사용 시 속도 +{p} %(애드온: 전부 적용)',
    'Add-on: 100 %':
        '애드온: 100 %',
    'Add-ons':
        '애드온',
    'Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).':
        '조건부 퍽은 발동 중으로 계산합니다(예: Resilience = 부상, Hope = 탈출구 전력 공급). 조건은 세부 내역에 표시됩니다. 공구 상자는 수리와 갈고리 파괴 시, 구급상자는 치료 시 적용됩니다. 애드온은 전부 적용됩니다(효과 감쇠 없음).',
    'Grundgeschwindigkeit':
        '기본 속도',
    'keine regulären Skill Checks, solange der Werkzeugkasten läuft':
        '공구 상자를 쓰는 동안 일반 스킬 체크 없음',
    '+ {n} weitere':
        '+ 그 외 {n}개',
    'Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '업데이트 잠김: OBS가 녹화 중입니다. 다시 시작하면 녹화가 끝납니다. 녹화를 중지한 뒤 ‘업데이트 후 다시 시작’을 다시 클릭하세요.',
    'Ohne berechenbare Wirkung: {names}.':
        '계산할 수 있는 효과 없음: {names}.',
    '1 = die Survivor leiden nach dem Heilen unter dem Effekt':
        '1 = 생존자가 치료 후 효과를 받는 중',
    'nur {name} zählt':
        '{name}만 적용',
    'Tokens':
        '토큰',
    '{ki} hat unverständlich geantwortet.':
        '{ki}의 답변을 읽을 수 없습니다.',
    '{ki} ist nicht erreichbar – keine Internetverbindung?':
        '{ki}에 연결할 수 없습니다 – 인터넷 연결이 없나요?',
    '{ki}: Zu viele Anfragen – gleich noch einmal versuchen.':
        '{ki}: 요청이 너무 많습니다 – 잠시 후 다시 시도하세요.',
    'Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen.':
        'API 키 없음 – 설정 → 연결 → {ki}에서 입력하세요.',
    'Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein Bild, kein Dateiname. Braucht einen eigenen API-Key.':
        '큰 클립 편집기의 ‘더보기’ › ‘AI와 템플릿’: 편집에 원하는 내용을 쓰면 {ki}가 단계를 제안하고, 적용하거나 버릴 수 있습니다. 요청과 숫자로 된 편집 정보만 전송됩니다 – 이미지나 파일 이름은 보내지 않습니다. 본인의 API 키가 필요합니다.',
    '{ki}':
        '{ki}',
    'Im Clip-Editor {ki} nutzen':
        '클립 편집기에서 {ki} 사용',
    'z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short':
        '예: 처음 10초 삭제, 0:40부터 2배속, 쇼츠로',
    'Vorschlagen':
        '제안',
    'Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst.':
        '요청과 숫자로 된 편집 정보(시간, 속도, 페이드 – 이미지와 파일 이름 없음)를 {ki}에게 보냅니다. 적용하기 전에는 아무것도 바뀌지 않습니다.',
    'Übernehmen':
        '적용',
    'Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z).':
        '제안된 단계를 실행합니다 – 한 번에 실행 취소(Ctrl+Z) 가능.',
    'Verwerfen':
        '버리기',
    'Vergisst den Vorschlag; der Schnitt bleibt, wie er ist.':
        '제안을 버립니다. 편집은 그대로 유지됩니다.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} nutzen“ einschalten und einen API-Key eintragen.':
        '꺼짐 – 설정 → 연결 → {ki}에서 ‘클립 편집기에서 {ki} 사용’을 켜고 API 키를 입력하세요.',
    'Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen.':
        '그사이에 편집이 바뀌었습니다 – 다시 제안을 요청하세요.',
    '{ki} hat keinen passenden Schritt gefunden.':
        '{ki}가 맞는 단계를 찾지 못했습니다.',
    'Übernommen – Strg+Z macht es rückgängig.':
        '적용됨 – Ctrl+Z로 되돌릴 수 있습니다.',
    'übersprungen: {why}':
        '건너뜀: {why}',
    'unbekannte Aktion':
        '알 수 없는 동작',
    'Zeiten fehlen':
        '시간 없음',
    'Bereich zu kurz oder ausserhalb':
        '범위가 너무 짧거나 벗어남',
    'Tempo nicht erlaubt':
        '제공되지 않는 속도',
    '{a}–{b} mit Tempo {f}×':
        '{a}–{b} {f}× 속도',
    'würde alles entfernen':
        '모두 제거하게 됨',
    '{a}–{b} herausgeschnitten':
        '{a}–{b} 잘라냄',
    'nur {a}–{b} behalten':
        '{a}–{b}만 남김',
    'Stelle ausserhalb':
        '시점이 범위를 벗어남',
    'Schnitt bei {a}':
        '{a}에서 분할',
    'keine Änderung':
        '변경 없음',
    'Blende ungültig':
        '제공되지 않는 페이드',
    'Standbild: Dauer ungültig':
        '정지 화면: 허용되지 않는 길이',
    'Untertitel zu kurz':
        '자막이 너무 짧음',
    '{n} weitere Schritte nicht ausgeführt (höchstens {max})':
        '단계 {n}개는 더 실행하지 않음(최대 {max}개)',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen.':
        '지금은 할 수 없습니다 – 현재 편집을 먼저 마친 후 적용하세요.',
    'Standbild bei {a} für {s} s':
        '{a}에서 {s}초 정지 화면',
    'Blende ohne Dauer':
        '길이 없는 페이드',
    'Blenden: ein {i} s, aus {o} s':
        '페이드: 인 {i}초, 아웃 {o}초',
    'Export-Art unbekannt':
        '알 수 없는 내보내기 형식',
    'Export-Art: {m}':
        '내보내기 형식: {m}',
    'nur bei Export-Art Short':
        '쇼츠 내보내기 형식에서만',
    'Text fehlt':
        '텍스트 없음',
    'Short-Titel „{t}“':
        '쇼츠 제목 ‘{t}’',
    'Untertitel: Zeiten fehlen':
        '자막: 시간 없음',
    'zu viele Untertitel':
        '자막이 너무 많음',
    'Untertitel {a}–{b}: „{t}“':
        '자막 {a}–{b}: ‘{t}’',
    '{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der {ki_site} erlauben („API-Key holen“ öffnet sie).':
        '{ki}: 이 API 키에는 모델 목록을 읽을 권한(‘api.model.read’)이 없습니다 – {ki_site}에서 허용하세요(‘API 키 받기’로 엽니다).',
    '{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen („API-Key holen“ öffnet sie).':
        '{ki}: 이 API 키로는 요청을 보낼 수 없습니다 – {ki_site}에서 확인하세요(‘API 키 받기’로 엽니다).',
    '{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen („API-Key holen“ öffnet die {ki_site}).':
        '{ki}: API 키가 받아들여지지 않습니다 – 설정 → 연결에서 확인하세요(‘API 키 받기’는 {ki_site}을 엽니다).',
    '{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → „Guthaben aufladen“.':
        '{ki}: API 계정에 크레딧이 남아 있지 않습니다 – 설정 → 연결 → ‘크레딧 추가’.',
    'API-Key holen':
        'API 키 받기',
    'Guthaben aufladen':
        '크레딧 추가',
    'Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen Key anlegen und hier einfügen.':
        '브라우저에서 {ki_site}의 ‘API keys’ 페이지({ki_site_host})를 엽니다. 거기서 키를 만들어 여기에 붙여 넣으세요.',
    'Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem {ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.':
        '브라우저에서 {ki_site}의 ‘Billing’ 페이지를 엽니다. API는 {ki} 구독과 별도로 선불로 결제하며, 거기서 월 지출 한도도 설정할 수 있습니다.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. Braucht einen eigenen API-Key.':
        '검색(Ctrl+F)에 ‘{ki}에게 묻기’ 행을 표시합니다. 그 행을 선택할 때만 질문과 설정, 페이지, 동작의 이름이 {ki}({ki_host})에게 전송됩니다 – 라운드, 맵, 게임 데이터는 절대 보내지 않습니다. 본인의 API 키가 필요합니다.',
    'Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet einen kleinen Betrag deines API-Guthabens).':
        '{ki}에게 작은 테스트 질문을 보내 API 키가 받아들여지는지 알려 줍니다(API 크레딧이 약간 사용됨).',
    'Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.':
        '이 PC에서 API 키를 제거합니다. 그러면 검색이 더 이상 {ki}에게 묻지 않습니다.',
    'In der Suche {ki} fragen können':
        '검색에서 {ki}에게 묻기',
    'API-Key':
        'API 키',
    'Key prüfen':
        '키 확인',
    'Key löschen':
        '키 삭제',
    '{ki}: Key funktioniert.':
        '{ki}: 키가 작동합니다.',
    '{ki}: prüfe den Key …':
        '{ki}: 키를 확인하는 중 …',
    '{ki}: kein API-Key eingetragen.':
        '{ki}: 입력한 API 키가 없습니다.',
    '{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).':
        '{ki}: API 키처럼 보이지 않습니다({ki_prefix}로 시작해야 함).',
    '{ki}: Key eingetragen.':
        '{ki}: 키가 입력되었습니다.',
    'Einrichtung':
        '설정',
    'Optional':
        '선택 사항',
    '{n} von {total} angesehen':
        '{total}개 중 {n}개 확인',
    'Killer – am häufigsten':
        '킬러 – 가장 많이',
    'Runden dieser Auswahl':
        '이 선택의 라운드',
    'Alle Runden der Auswahl':
        '선택의 모든 라운드',
    'Weitere Auswertungen':
        '추가 분석',
    'Region: {name}':
        '지역: {name}',
    'Killer: {name}':
        '킬러: {name}',
    'Map: {name}':
        '맵: {name}',
    'Modus: {name}':
        '모드: {name}',
    'Ohne Farming':
        '파밍 제외',
    'Diesen Filter entfernen – die Statistik zeigt dann wieder alle.':
        '이 필터 제거 – 통계가 다시 전체를 보여 줍니다.',
    'Zurück zur Übersicht der Statistik.':
        '통계 개요로 돌아가기.',
    'Öffnet „{name}“ mit allen Zahlen dazu.':
        '„{name}“을(를) 모든 수치와 함께 엽니다.',
    'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.':
        '이 선택의 전체 라운드 목록을 엽니다 – 거기서 라운드를 수정, 삭제, 내보낼 수 있습니다.',
    'Favoriten':
        '즐겨찾기',
    'Favorit':
        '즐겨찾기',
    'Favorit an/aus':
        '즐겨찾기 켜기/끄기',
    'Realm …':
        '렐름 …',
    'Nur die Maps eines Realms zeigen.':
        '한 렐름의 맵만 표시합니다.',
    'Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese.':
        '맵을 즐겨찾기로 표시합니다 – 위의 „즐겨찾기“는 이것만 보여 줍니다.',
    'Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder Rechtsklick auf eine Kachel.':
        '아직 즐겨찾기가 없습니다. 맵을 클릭하고 오른쪽의 „즐겨찾기“를 누르거나 타일을 오른쪽 클릭하세요.',
    'Nur Fehler':
        '오류만',
    'Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.':
        '모든 줄을 표시합니다. 숫자는 로그에 있는 줄 수입니다.',
    'Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen dieser Art das Log hält.':
        '이 종류만 표시합니다 – 한 번 더 클릭하면 추가하거나 뺍니다. 숫자는 이 종류의 줄 수입니다.',
    'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.':
        '오류만 표시합니다 – 무엇이 잘못됐는지 빠르게 확인합니다.',
    'schnellste':
        '가장 빠름',
    'Schritt {n} von {total}':
        '{n}/{total}단계',
    'Sprache':
        '언어',
    'Sprache dieses Programms:':
        '이 프로그램의 언어:',
    'Weiter':
        '다음',
    'Zurück':
        '뒤로',
    'Überspringen':
        '건너뛰기',
    'Einrichtung: {step}':
        '설정: {step}',
    'Aufgeteilt':
        '세부 항목',
    'CPU-Temperatur':
        'CPU 온도',
    'GPU gedrosselt':
        'GPU 스로틀링',
    'GPU-Leistung':
        'GPU 전력',
    'GPU-Speicher':
        'GPU 메모리',
    'GPU-Temperatur':
        'GPU 온도',
    'Hotspot':
        '핫스팟',
    'Höchstwert':
        '최고',
    'Höchstwerte':
        '최고 값',
    'RAM':
        'RAM',
    'Runden, zusammen {time}':
        '라운드, 총 {time}',
    'VRAM':
        'VRAM',
    'Wert':
        '값',
    '{n} von {total}':
        '{n}/{total}',
    'Ø CPU-Temperatur':
        '평균 CPU 온도',
    'Ø GPU-Last':
        '평균 GPU 부하',
    'Ø GPU-Leistung':
        '평균 GPU 전력',
    'Ø GPU-Temperatur':
        '평균 GPU 온도',
    'über {n} Runden':
        '{n}라운드 기준',
    'Bilanz: Ø 2,8 Kills · 12 Runden':
        '기록: 평균 2.8처치 · 12라운드',
    'Infos und Schrift (Name, Timer, Bilanz, Server)':
        '정보와 텍스트(이름, 타이머, 기록, 서버)',
    'Eigenes Element unter der Karte':
        '맵 아래의 별도 요소',
    'Eigenes Element über der Karte':
        '맵 위의 별도 요소',
    'Eigenes Element, eigene Position':
        '별도 요소, 별도 위치',
    'Mit der Karte verbunden, unten':
        '맵에 붙임, 아래',
    'Mit der Karte verbunden, oben':
        '맵에 붙임, 위',
    'Infos':
        '정보',
    'INFOS':
        '정보',
    'In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine Sofort-Clips (F8) und keinen Vorlauf.':
        'OBS의 리플레이 버퍼가 켜져 있지 않습니다 – OBS: 설정 → 출력 → 리플레이 버퍼 → ‘리플레이 버퍼 사용’을 켜고 적용하세요. 없으면 즉석 클립(F8)과 사전 녹화가 없습니다.',
    'Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)':
        'OBS에서 리플레이 버퍼가 켜져 있지 않음(설정 → 출력 → 리플레이 버퍼)',
    'Karten im selben Balken gleich breit':
        '같은 여백의 카드를 같은 너비로',
    'Zu einer Spalte zusammenführen':
        '한 열로 합치기',
    'Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – untereinander ergeben sie eine Spalte mit bündigen Rändern.':
        '같은 검은 여백에 있는 카드들을 그중 가장 넓은 카드 너비로 그립니다 – 위아래로 쌓으면 가장자리가 맞는 하나의 열이 됩니다.',
    'Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der Systemwerte. Rückgängig mit Strg+Z.':
        '오늘은 시스템 값 아래, 음악은 오늘 아래, 모두 같은 너비로 – 시스템 값 여백에 하나의 열. Ctrl+Z로 되돌립니다.',
    'Cover':
        '커버',
    'Wie der Stil':
        '스타일에 따름',
    'Rund':
        '둥글게',
    'Eckig':
        '사각형',
    '{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr (der schwarze Balken ist voll).':
        '{what}은(는) 여기서 최대 크기입니다 – {cap}%부터는 슬라이더가 아무것도 바꾸지 않습니다(검은 여백이 꽉 참).',
    'Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).':
        '‘맵이 여백보다 커질 수 있음’을 켜면 더 커집니다(그러면 게임 화면 안으로 들어감).',
    'Spielbild':
        '게임 화면',
    'Map-Name':
        '맵 이름',
    'Gold (Standard)':
        '골드(기본)',
    'Blutrot':
        '핏빛 빨강',
    'Eisblau':
        '얼음 파랑',
    'Giftgrün':
        '독성 초록',
    'Lila':
        '보라',
    '„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit':
        '‘오늘’: 라운드, 플레이 시간, 평균 처치/탈출, 시계',
    'Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den Grössenregler („Heute“ wählen).':
        '매치에서 맵이 화면에 있는 동안 표시되는 별도 카드: 오늘 플레이한 라운드 수, 플레이 시간, 통계 페이지 기준 평균 처치 또는 탈출, 현재 시각. 위치는 아래, 크기는 크기 슬라이더로(‘오늘’ 선택).',
    'Dunkle Fläche hinter „Heute“':
        '‘오늘’ 뒤 어두운 영역',
    'Vorlage':
        '프리셋',
    # 1.57.42: own presets
    'Eigene Vorlagen':
        '내 프리셋',
    'Eigene: {name}':
        '내 프리셋: {name}',
    'Gib zuerst einen Namen für die Vorlage ein.':
        '먼저 프리셋 이름을 입력하세요.',
    'Speichert Position und Grösse aller Elemente unter diesem Namen – danach oben unter „Vorlage“ wählbar.':
        '모든 요소의 위치와 크기를 이 이름으로 저장합니다. 이후 위의 「프리셋」에서 고를 수 있습니다.',
    'Wähle oben unter „Vorlage“ eine eigene Vorlage aus.':
        '위의 「프리셋」에서 내 프리셋을 고르세요.',
    'Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).':
        '위의 「프리셋」에서 고른 내 프리셋(또는 입력한 이름의 프리셋)을 삭제합니다.',
    'Eigene Vorlage löschen':
        '내 프리셋 삭제',
    'Vorlage anwenden':
        '프리셋 적용',
    'Alles links':
        '모두 왼쪽',
    'Alles rechts':
        '모두 오른쪽',
    'Verteilt: Karte links, Werte rechts':
        '분산: 맵은 왼쪽, 값은 오른쪽',
    'Vorlage „{name}“ angewendet.':
        '프리셋 ‘{name}’ 적용됨.',
    'Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt die vorherige zurück.':
        '맵, 시스템 값, ‘오늘’, 음악을 선택한 배치로 한 번에 옮깁니다. ‘실행 취소’로 이전 배치를 되돌립니다.',
    'Weich ein- und ausblenden':
        '부드럽게 나타나고 사라지기',
    'In kleinen DBD-Fenstern ausblenden':
        '작은 DBD 창에서는 숨기기',
    'Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und aufgenommen.':
        '작은 DBD 창({w}×{h}) – 오버레이 숨겨짐, 라운드는 계속 집계되고 녹화됩니다.',
    'Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '업데이트 잠김: 라운드가 진행 중입니다. 라운드가 끝난 후 ‘업데이트 후 다시 시작’을 다시 클릭하세요.',
    'Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby war schon voll.':
        '선택 범위의 모든 파밍 라운드입니다(‘파밍 숨기기’가 켜져 있어도 표시). 잘못 인식됐다면 ‘최근 라운드’에서 바꾸세요. 대기 시간 즉시: 로비가 이미 가득 찼습니다.',
    'Keine Farming-Runden in dieser Auswahl.':
        '이 선택에는 파밍 라운드가 없습니다.',
    '{n} als Killer · {m} als Survivor':
        '살인마 {n}회 · 생존자 {m}회',
    'Spielzeit':
        '플레이 시간',
    'vom Map-Banner bis zum Rundenende':
        '맵 배너부터 라운드 종료까지',
    'BP':
        'BP',
    '{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.':
        '저장된 매치 {n}개에 로드아웃이 있지만 이 선택에는 하나도 없습니다. 사용자 지정 게임은 역할 필터 ‘사용자 지정 게임’에서만, 파밍 라운드는 ‘파밍 숨기기’가 켜져 있으면 집계되지 않으며, 1분 미만이거나 첫 Fog Scout 라운드보다 이전이거나 삭제한 매치는 전혀 집계되지 않습니다.',
    'DBD-Fenster wieder gross genug – Overlay wieder an.':
        'DBD 창이 다시 충분히 커졌습니다 – 오버레이가 다시 켜졌습니다.',
    'Overlay anzeigen':
        '오버레이 표시',
    'Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.':
        '마스터 스위치: 끄기 = 프로그램이 게임에 아무것도 표시하지 않습니다(맵, 시스템 값, 오늘, 음악). 인식, 통계, 녹화는 계속됩니다. 개요에도 버튼이 있습니다.',
    'Overlay eingeschaltet.':
        '오버레이가 켜졌습니다.',
    'Overlay ausgeschaltet – die Erkennung läuft weiter.':
        '오버레이가 꺼졌습니다 – 인식은 계속됩니다.',
    'Overlay ausschalten':
        '오버레이 끄기',
    'Overlay einschalten':
        '오버레이 켜기',
    'Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die Erkennung, Statistik und Aufnahmen laufen weiter.':
        '프로그램이 게임에 표시하는 모든 것을 숨깁니다 – 맵, 시스템 값, 오늘, 음악. 인식, 통계, 녹화는 계속됩니다.',
    'Zeigt das Overlay im Spiel wieder an.':
        '게임에 오버레이를 다시 표시합니다.',
    'Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. Die Musik hat ihr eigenes Häkchen.':
        '맵, 시스템 값, ‘오늘’이 갑자기 나타나지 않고 1/3초 동안 부드럽게 나타나고 사라집니다. 음악에는 별도 체크 상자가 있습니다.',
    'Unter „Heute“':
        '‘오늘’ 아래',
    'Unter der Musik':
        '음악 아래',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.':
        '‘오늘’ 뒤에 모서리가 둥근 반투명 어두운 영역.',
    'HEUTE':
        '오늘',
    'ENTKOMMEN ':
        '탈출 ',
    'HEUTE ':
        '오늘 ',
    'UHR ':
        '시간 ',
    '{n} RUNDEN · {time}':
        '{n}라운드 · {time}',
    'Ø KILLS ':
        '평균 처치 ',
    'NORMAL ':
        '일반 ',
    'FARMING ':
        '파밍 ',
    'BP/H ':
        'BP/시 ',
    'OLED-Schwarz':
        'OLED 블랙',
    'Hintergründe fast schwarz statt dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder Akzentfarbe. Im hellen Modus ohne Wirkung.':
        '배경을 짙은 회색 대신 거의 검은색으로 – OLED 화면에 어울리며 모든 강조 색상과 맞습니다. 라이트 모드에서는 효과가 없습니다.',
    'Eigene Farbe':
        '사용자 지정 색상',
    'Eigene Farbe …':
        '사용자 지정 색상 …',
    'Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar ist.':
        '원하는 색상을 고르세요 – 프로그램이 모든 것을 읽을 수 있을 때까지 밝기를 조정합니다.',
    '„Läuft gerade“: Titel, Interpret und Cover':
        '‘지금 재생 중’: 제목, 아티스트, 커버',
    'Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.':
        'Windows 미디어 컨트롤(Windows 볼륨 플라이아웃과 같은 목록)에서 제목과 아티스트를 읽습니다 – 표시만 하며, 프로그램은 아무것도 제어하거나 저장하지 않습니다.',
    'Unter den Systemwerten':
        '시스템 값 아래',
    'Rechts unten im Balken':
        '여백 오른쪽 아래',
    'Links unten im Balken':
        '여백 왼쪽 아래',
    'MUSIK':
        '음악',
    'läuft gerade':
        '지금 재생 중',
    'Albumcover zeigen':
        '앨범 커버 표시',
    'Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik':
        '동영상도 표시(YouTube, Twitch …) – 끄기: 음악만',
    'Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, ein Video nicht.':
        '미디어 컨트롤은 브라우저 동영상도 알려 줍니다. 켜기: 동영상이 ‘▶ 제목’으로, 아래에 채널이 표시됩니다. 끄기: 카드에 음악만 표시됩니다. 앨범으로 구분합니다: 음악 서비스는 앨범을 알려 주고 동영상은 그렇지 않습니다.',
    'Balken in der Farbe des Covers':
        '커버 색상의 진행 막대',
    'Dunkle Fläche hinter Karte und Infos':
        '맵과 정보 줄 뒤 어두운 영역',
    'Dunkle Fläche hinter den Systemwerten':
        '시스템 값 뒤 어두운 영역',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter „Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.':
        '맵, 타이머, 정보 줄 뒤(‘맵 대기 중’ 뒤에도) 모서리가 둥근 반투명 어두운 영역 – 게임의 밝은 부분 위에서도 읽기 쉽습니다.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.':
        '시스템 값과 ‘오늘’ 뒤에 모서리가 둥근 반투명 어두운 영역.',
    'Restzeit statt Länge (−1:46)':
        '길이 대신 남은 시간(−1:46)',
    'Dunkle Fläche hinter der Musikkarte':
        '음악 카드 뒤 어두운 영역',
    'Weich ein- und ausblenden (auch beim nächsten Lied)':
        '부드럽게 나타나고 사라지기(다음 곡에서도)',
    'Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.':
        '진행 막대가 Spotify처럼 앨범 커버의 주요 색상을 따릅니다. 회색 커버: 흰색.',
    'Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.':
        '막대 오른쪽에 곡의 전체 길이 대신 남은 시간을 표시합니다.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die Karte über hellen Stellen im Spiel liegt.':
        '커버와 텍스트 뒤에 모서리가 둥근 반투명 어두운 영역 – 카드가 게임의 밝은 부분 위에 있을 때 읽기 쉽습니다.',
    'Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein neues Lied beginnt.':
        '음악 카드가 갑자기 나타나지 않고 1/3초 동안 부드럽게 나타나고 사라집니다 – 새 곡이 시작될 때도.',
    'Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.':
        '제목과 아티스트 왼쪽에 곡의 이미지 – Windows가 제공하며 메모리에만 남습니다.',
    'Gross – Cover oben, Titel darunter':
        '크게 – 위에 커버, 아래에 제목',
    'Kompakt – Cover links':
        '작게 – 왼쪽에 커버',
    'Fortschritt des Lieds zeigen':
        '곡 진행 상황 표시',
    'Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.':
        '제목과 아티스트 아래에 곡이 얼마나 진행되었는지 막대와 길이로 표시합니다 – Spotify처럼.',
    'KARTE · Strg+Mausrad = Grösse':
        '맵 · Ctrl+휠 = 크기',
    'Ziehst: {name}':
        '끄는 중: {name}',
    'Unter der Maus: {name}':
        '마우스 아래: {name}',
    'Kartenstil':
        '맵 스타일',
    'Kartenstil: {style}.':
        '맵 스타일: {style}.',
    'Map wählen …':
        '맵 선택 …',
    'Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten Match übernimmt die automatische Erkennung wieder.':
        '맵 페이지로: 맵을 직접 표시합니다(더블 클릭 또는 ‘표시’). 다음 매치에서 다시 자동 인식이 맡습니다.',
    'Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über „Map wählen“.':
        '매치에서 맵 배너가 나오면 자동으로 나타납니다 – 또는 ‘맵 선택’으로 직접.',
    'Wann zeigen':
        '표시 시점',
    'Alle Maps':
        '모든 맵',
    'Zuletzt gespielt':
        '최근 플레이',
    'Suchen: Name, Realm, Abkürzung …':
        '검색: 이름, 렐름, 약어 …',
    'Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die Erkennung übernimmt beim nächsten Match wieder.':
        '클릭 또는 Enter = 크게 보기 · 더블 클릭 또는 Ctrl+Enter = 지금 표시. 다음 매치에서 다시 인식 기능이 맡습니다.',
    'Zurück zu den Karten des Realms (Esc).':
        '렐름의 맵으로 돌아가기(Esc).',
    'Allgemein':
        '일반',
    'Alle Einstellungen zurücksetzen':
        '모든 설정 초기화',
    'Alle Einstellungen zurückgesetzt.':
        '모든 설정이 초기화되었습니다.',
    'Standard wiederherstellen':
        '기본값 복원',
    'Ausschalten':
        '끄기',
    '{free} von {total} Regionen freigegeben':
        '지역 {total}개 중 {free}개 허용됨',
    'DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.':
        'DBD 실행 중 – 변경 사항은 DBD를 다시 시작한 후에 적용됩니다.',
    'Suchen …':
        '검색 …',
    'Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, Server-Auswahl im Programm …). Runden, Match-Daten und eigene Bilder bleiben; das Programm startet danach neu. Vorher sichern: „Einstellungen exportieren“.':
        '모든 설정을 처음 상태로 되돌립니다(오버레이, 단축키, 인식, 프로그램의 지역 선택 …). 라운드, 매치 데이터, 내 이미지는 유지되며 그 후 프로그램이 다시 시작됩니다. 먼저 백업하세요: ‘설정 내보내기’.',
    'Grösse {pct} %':
        '크기 {pct}%',
    'Eigene Einstellungen dieser Map: {what}':
        '이 맵의 개별 설정: {what}',
    'Eigene Grösse und Drehung zurücksetzen':
        '개별 크기와 회전 초기화',
    'Kartenbild ersetzen …':
        '맵 이미지 교체 …',
    'Im schwarzen Rand, solange die Karte im Match zu sehen ist. Das meiste kommt von Windows und vom NVIDIA-Treiber. CPU-Temperatur, CPU-Leistung, Hotspot und FPS misst nur HWiNFO („Shared Memory Support“ an). Fehlt ein Wert, fehlt auch sein Feld. FPS zeigen auch Steam und die Xbox Game Bar, ohne HWiNFO.':
        '매치에서 맵이 화면에 있는 동안 검은 여백에 표시됩니다. 대부분의 값은 Windows와 NVIDIA 드라이버에서 가져옵니다. CPU 온도, CPU 전력, 핫스팟, FPS는 HWiNFO만 측정합니다(‘Shared Memory Support’ 켜기). 값이 없으면 해당 항목도 표시되지 않습니다. FPS는 HWiNFO 없이도 Steam과 Xbox Game Bar에서 볼 수 있습니다.',
    'Stärkster CPU-Kern (Last)':
        '가장 바쁜 CPU 코어(부하)',
    'CPU-Leistung in Watt (HWiNFO)':
        'CPU 전력(와트, HWiNFO)',
    'In jeder Darstellung':
        '모든 표시 방식',
    'KERN MAX':
        '최대 코어',
    '{n} % Leistung':
        '전력 {n} %',
    'Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.':
        '부하가 가장 높은 프로세서 코어입니다. DBD는 적은 수의 코어만 사용하므로 CPU 부하가 낮아 보여도 코어 하나가 가득 찰 수 있습니다. HWiNFO에서, 없으면 Windows에서 가져옵니다. 모든 표시 방식에 적용됩니다. 기본값은 꺼짐입니다.',
    'Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.':
        '프로세서가 지금 소비하는 전력이며 HWiNFO가 있을 때만 표시됩니다. 모든 표시 방식에 적용됩니다. 기본값은 꺼짐입니다.',
    'Standard (wie ausgeliefert)':
        '표준(처음 상태)',
    'Fenster {size}':
        '창 {size}',
    'alle Fenstergrössen':
        '모든 창 크기',
    'Gilt für: {window}':
        '적용 대상: {window}',
    'Gilt für: {maps} · {window}':
        '적용 대상: {maps} · {window}',
    'nur {map}':
        '{map}만',
    'alle Maps (keine Map eingeblendet)':
        '모든 맵(화면에 맵 없음)',
    'Letzte 7 Tage':
        '최근 7일',
    'Letzte 30 Tage':
        '최근 30일',
    'Rolle/Killer':
        '역할/살인마',
    'Weitere 100 Runden anzeigen':
        '라운드 100개 더 보기',
    'Runden exportieren':
        '라운드 내보내기',
    '{n} Runden exportiert: {path}':
        '라운드 {n}개 내보냄: {path}',
    'Median':
        '중앙값',
    '{n} Runden':
        '{n}라운드',
    'Längste':
        '최장',
    'Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 ältere an.':
        '목록에는 선택의 최신 라운드 100개가 표시되며, 클릭할 때마다 이전 라운드 100개가 추가됩니다.',
    'Server-Tab öffnen':
        '서버 탭 열기',
    'Match-Daten einrichten …':
        '매치 데이터 설정 …',
    'Einrichten …':
        '설정 …',
    'Noch keine Runden heute':
        '오늘은 아직 라운드 없음',
    'Stats-Seite':
        '통계 페이지',
    'nicht eingerichtet':
        '설정 안 됨',
    'Match-Daten':
        '매치 데이터',
    'Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, danach zählen Kills, Entkommen und Bloodpoints in der Statistik.':
        '설정 → 매치 데이터 → 공식 매치 데이터로: 유저스크립트를 브라우저에 한 번 넣으면 처치, 탈출, 블러드포인트가 통계에 집계됩니다.',
    'CPU DROSSELT (TEMP.)':
        'CPU 스로틀링(온도)',
    'CPU gedr.':
        'CPU 스로틀',
    'GPU gedr.':
        'GPU 스로틀',
    'CPU gedrosselt':
        'CPU 스로틀링',
    'CPU Ø W':
        'CPU 평균 W',
    'CPU-Leistung':
        'CPU 전력',
    'Kern Ø %':
        '코어 평균 %',
    'Ø CPU-Leistung':
        '평균 CPU 전력',
    'Ø stärkster CPU-Kern':
        '가장 바쁜 CPU 코어 평균',
    'Niedrigstes FPS-Tief':
        '최저 FPS low',
    'Ø FPS':
        '평균 FPS',
    'Ø FPS-Tief':
        '평균 FPS low',
    'FPS Ø':
        'FPS 평균',
    'FPS Tief':
        'FPS low',
    'Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden':
        '클릭: 정렬 · 오른쪽 클릭: 열 표시/숨기기',
    'Alle Spalten zeigen':
        '모든 열 표시',
    'Exportieren …':
        '내보내기 …',
    'Zeitraum':
        '기간',
    'Von':
        '시작',
    'Bis':
        '끝',
    'TT.MM.JJJJ HH:MM – auch nur ein Datum (ganzer Tag) oder nur eine Uhrzeit (heute); leer = offen.':
        'DD.MM.YYYY HH:MM – 날짜만(하루 전체) 또는 시간만(오늘)도 됩니다. 비워 두면 제한 없음.',
    'Gestern':
        '어제',
    'Alles':
        '전체',
    'Eigener Zeitraum':
        '사용자 지정 기간',
    'Filter':
        '필터',
    'Custom Games einschliessen':
        '사용자 지정 게임 포함',
    'Farming-Runden einschliessen':
        '파밍 라운드 포함',
    'Spalten':
        '열',
    'Start':
        '시작',
    'Realm':
        '렐름',
    'Ping (ms)':
        '핑(ms)',
    'Kills':
        '처치',
    'Normal':
        '일반',
    'ja':
        '예',
    'nein':
        '아니요',
    'CSV-Datei (Excel)':
        'CSV 파일(Excel)',
    'Textliste (eine Zeile je Runde)':
        '텍스트 목록(라운드당 한 줄)',
    '{n} Runden, {m} Spalten':
        '라운드 {n}개, 열 {m}개',
    'Zeitangabe nicht lesbar: „{text}“ – Format TT.MM.JJJJ HH:MM.':
        '시간 ‘{text}’을(를) 읽을 수 없습니다 – 형식 DD.MM.YYYY HH:MM.',
    'Nichts zu kopieren – keine Runde passt, oder keine Spalte gewählt.':
        '복사할 것이 없습니다 – 일치하는 라운드가 없거나 선택한 열이 없습니다.',
    'Nichts zu speichern – keine Runde passt, oder keine Spalte gewählt.':
        '저장할 것이 없습니다 – 일치하는 라운드가 없거나 선택한 열이 없습니다.',
    'In Zwischenablage kopieren':
        '클립보드에 복사',
    'Als Datei speichern …':
        '파일로 저장 …',
    'Schliessen':
        '닫기',
    '{n} Runden in die Zwischenablage kopiert.':
        '라운드 {n}개를 클립보드에 복사했습니다.',
    'Spalte „{name}“ mit ausgeben.':
        '‘{name}’ 열을 포함합니다.',
    'Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl – als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind vorbelegt.':
        '내보내기 창을 엽니다: 기간(시작–끝도 가능), 역할, 살인마, 맵, 지역, 원하는 열 – Excel용 CSV 또는 클립보드용 텍스트 목록. 통계의 필터가 미리 설정됩니다.',
    'Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – zum Einfügen in Discord, Excel oder einen Editor.':
        '선택한 형식(CSV 또는 텍스트 목록)으로 라운드를 클립보드에 복사합니다 – Discord, Excel, 편집기에 붙여 넣을 수 있습니다.',
    'Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) oder Textliste (.txt).':
        '라운드를 파일로 저장합니다: CSV(세미콜론, BOM 포함 UTF-8 – Excel에서 바로 열림) 또는 텍스트 목록(.txt).',
    'Schliesst das Fenster.':
        '창을 닫습니다.',
    'Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.':
        '끄기: 사용자 지정 게임(직접 만든 로비, 봇)은 제외됩니다.',
    'Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.':
        '끄기: 파밍 라운드(크로스플레이 꺼짐 또는 파밍 지역)는 제외됩니다.',
    'Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.':
        '라운드당 한 줄, 열은 세미콜론으로 구분, 머리글 줄 포함.',
    'Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – zum Einfügen in einen Chat.':
        '라운드당 한 줄, 선택한 열은 ‘ · ’로 구분, 머리글 없음 – 채팅에 붙여 넣기용.',
    'Verbindungen':
        '연결',
    'Ton':
        '소리',
    'Aufräumen':
        '정리',
    'Port':
        '포트',
    'Passwort':
        '비밀번호',
    'Verbindung testen':
        '연결 테스트',
    'Aufnahmeordner wählen …':
        '녹화 폴더 선택 …',
    '(kein Ordner gewählt)':
        '(선택한 폴더 없음)',
    'Platz für Aufnahmen':
        '녹화 공간',
    'Ganze Platte (Älteste weg, wenn sie voll wird)':
        '드라이브 전체(가득 차면 가장 오래된 것부터 삭제)',
    'Vorlauf aus dem OBS-Wiederholungspuffer sichern':
        'OBS 리플레이 버퍼로 사전 녹화 유지',
    'Ordner für die Aufnahmen (z. B. auf der externen Platte)':
        '녹화 폴더(예: 외장 드라이브)',
    'Aufnahmeordner: {path}':
        '녹화 폴더: {path}',
    'Verbinde mit OBS …':
        'OBS에 연결하는 중 …',
    'Aufnahme: {text}':
        '녹화: {text}',
    'Aufnahme gespeichert: {file}':
        '녹화 저장됨: {file}',
    'Aufnahmen gelöscht (Platz): {n}':
        '녹화 삭제됨(공간): {n}',
    'OBS hat die Verbindung geschlossen':
        'OBS가 연결을 닫았습니다',
    'OBS antwortet nicht auf die Anfrage {kind}':
        'OBS가 {kind} 요청에 응답하지 않습니다',
    'OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})':
        'OBS에 연결할 수 없습니다 – OBS가 WebSocket 서버를 켠 채로 실행 중인가요? ({error})',
    'Keine Antwort von obs-websocket':
        'obs-websocket에서 응답 없음',
    'Kein obs-websocket auf diesem Port':
        '이 포트에 obs-websocket 없음',
    'Falsche WebSocket-Antwort':
        '잘못된 WebSocket 응답',
    'Unerwartete Begrüssung von OBS':
        'OBS의 예기치 않은 인사 메시지',
    'Unerwartete Antwort von OBS':
        'OBS의 예기치 않은 응답',
    'OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)':
        'OBS가 비밀번호를 요구합니다(OBS: 도구 → WebSocket 서버 설정)',
    'OBS hat die Anmeldung abgelehnt – Passwort falsch?':
        'OBS가 로그인을 거부했습니다 – 비밀번호가 틀렸나요?',
    'OBS {version} verbunden':
        'OBS {version} 연결됨',
    'nimmt gerade auf':
        '녹화 중',
    'bereit':
        '준비됨',
    'Wiederholungspuffer läuft':
        '리플레이 버퍼 실행 중',
    'Wiederholungspuffer aus (kein Vorlauf)':
        '리플레이 버퍼 꺼짐(사전 녹화 없음)',
    'Ordner: {folder}':
        '폴더: {folder}',
    'Ordner/Laufwerk nicht gefunden':
        '폴더/드라이브를 찾을 수 없음',
    'Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen':
        '녹화 드라이브가 거의 가득 참 – 이 라운드는 녹화되지 않습니다',
    'OBS nimmt schon auf (von Hand?) – nichts gestartet':
        'OBS가 이미 녹화 중입니다(직접 시작?) – 아무것도 시작하지 않았습니다',
    'Nimmt die Runde auf':
        '라운드 녹화 중',
    "Aufnahme liegt in OBS' eigenem Ordner: {path}":
        '녹화가 OBS 자체 폴더에 있습니다: {path}',
    'Gespeichert: {file}':
        '저장됨: {file}',
    'Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.':
        '프로그램은 맵 배너에서 OBS 녹화를 시작하고 인식된 라운드 종료에서 중지합니다(obs-websocket, 이 PC 안에서만). OBS가 실행 중이어야 합니다.',
    'Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer und ob der Aufnahmeordner erreichbar ist.':
        'OBS에 한 번 연결해 버전, 녹화 여부, 리플레이 버퍼, 녹화 폴더에 접근할 수 있는지 보여 줍니다.',
    'Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.':
        'OBS 리플레이 버퍼가 실행 중이면 맵 배너에서 저장됩니다 – 그러면 시작(스폰) 부분이 빠지지 않지만 파일에 로비와 로딩 화면도 들어갑니다. 1.5.5부터 기본값은 꺼짐입니다(사용자 요청: 라운드만). 파일은 라운드 옆에 ‘(Vorlauf)’로 저장됩니다.',
    'Wiederholungspuffer mit DBD starten und stoppen':
        'DBD와 함께 리플레이 버퍼 시작/중지',
    'Nur das DBD-Fenster aufnehmen':
        'DBD 창만 녹화',
    'Bildquelle {name} über {over} gelegt':
        '이미지 소스 {name}을(를) {over} 위에 배치함',
    'Bildquelle angelegt: {name} (Szene „{scene}“)':
        '이미지 소스 생성됨: {name}(장면 ‘{scene}’)',
    'Bildquelle in der Szene „{scene}“ ausgeblendet: {name}':
        '장면 ‘{scene}’에서 이미지 소스 숨겨짐: {name}',
    'Bildquelle zur Szene „{scene}“ hinzugefügt: {name}':
        '장면 ‘{scene}’에 이미지 소스 추가됨: {name}',
    'Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        '장면 ‘{scene}’에서 이미지 소스 다시 표시됨: {name}',
    'Bildquelle {name} zeigt jetzt {exe}':
        '이미지 소스 {name}이(가) 이제 {exe}을(를) 표시합니다',
    'DBD-Fenster in OBS nicht eingerichtet: {error}':
        'OBS에서 DBD 창이 설정되지 않았습니다: {error}',
    'OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin keine Sofort-Clips (F8) und kein Vorlauf.':
        'OBS가 리플레이 버퍼를 시작하지 못했습니다(OBS가 출력 오류를 보고함, 대부분 인코더 – 자세한 내용은 OBS 로그). 프로그램은 다음 DBD 시작 때만 다시 시도합니다. 그때까지 즉석 클립(F8)과 사전 녹화가 없습니다.',
    "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows auf. Aus: die Quelle wird nur ausgeblendet, deine eigene Bildschirmaufnahme bleibt unangetastet.":
        "프로그램이 OBS에 창 캡처 ‘Fog Scout – DBD-Fenster’를 만들고(송출 중인 장면 맨 위, 캔버스에 맞춤) Steam, Epic 또는 Store로 전환합니다. 그러면 게임만 녹화됩니다 – Discord, 알림, 이 프로그램의 오버레이 없이. 여기서 OBS는 Windows를 통해 캡처합니다. 끄기: 소스는 숨겨질 뿐이며 사용자의 디스플레이 캡처는 그대로 둡니다.",
    'Das Programm startet den Wiederholungspuffer in OBS, sobald DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er ausserhalb des Spiels nichts und du musst nicht daran denken.':
        'DBD가 실행되면 바로 OBS 리플레이 버퍼를 시작하고 DBD를 닫으면 중지합니다 – 게임 밖에서는 자원을 쓰지 않고 신경 쓸 필요도 없습니다.',
    'Nachlauf nach dem Rundenende':
        '라운드 종료 후 추가 녹화',
    'Overlay mit in die Aufnahme':
        '녹화에 오버레이 포함',
    'Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.':
        '창 캡처에는 이 프로그램의 오버레이(별도 창)가 들어가지 않습니다. 체크하면 프로그램이 보이는 오버레이 – 맵, 줄, 시스템 값, 오늘, 음악 – 를 캐시 폴더에 이미지로 쓰고, OBS에서 오버레이가 DBD 창 위에 놓인 바로 그 위치에 이미지 소스 ‘Fog Scout – Overlay’를 만듭니다. ‘DBD 창만 녹화’와 함께일 때만. 디스플레이 캡처에는 오버레이가 어차피 보입니다. 끄기: 소스는 숨겨질 뿐입니다.',
    'Overlay in OBS nicht eingerichtet: {error}':
        'OBS에서 오버레이가 설정되지 않았습니다: {error}',
    '{n} s':
        '{n}초',
    'keiner':
        '없음',
    'Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.':
        '녹화 드라이브가 연결되지 않음 – 라운드가 녹화되지 않습니다.',
    'OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})':
        'OBS가 실행 중이 아님 – 라운드가 녹화되지 않습니다. ({error})',
    'OBS bereit – Runden werden aufgenommen':
        'OBS 준비됨 – 라운드가 녹화됩니다',
    'Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).':
        '녹화가 손상된 것 같습니다({why}): {file} – OBS 설정(인코더, 드라이브)을 확인하세요.',
    'Aufnahme':
        '녹화',
    'Vorlauf und Runde zu einer Datei zusammenfügen':
        '사전 녹화와 라운드를 하나의 파일로 합치기',
    'Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme – ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.':
        '라운드 후 ffmpeg가 사전 녹화를 녹화 앞에 붙입니다 – 재인코딩 없이 몇 초면 끝납니다. 1.5.5부터 기본값은 꺼짐: 사용자의 PC에서 합친 파일의 라운드 부분이 너무 빠르게 재생되었습니다. 실패하면 두 파일이 모두 남습니다.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; bis dahin bleibt der Vorlauf eine eigene Datei.':
        'ffmpeg가 없습니다(imageio-ffmpeg 패키지) – start.bat이 다음 시작 때 설치합니다. 그때까지 사전 녹화는 별도 파일로 남습니다.',
    'Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben':
        '저장됨: {file} – 사전 녹화는 합쳐지지 않고 옆에 별도 파일로 있습니다',
    'Clip-Marke setzen':
        '클립 표시 설정',
    'Clip-Marke {n} bei {pos} gesetzt.':
        '클립 표시 {n}을(를) {pos}에 설정했습니다.',
    'Keine Aufnahme läuft – keine Clip-Marke gesetzt.':
        '진행 중인 녹화가 없습니다 – 클립 표시를 설정하지 않았습니다.',
    'Aufnahmen':
        '녹화',
    'Aufnahmen einrichten …':
        '녹화 설정 …',
    'Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).':
        '녹화 설정(폴더, 연결)을 엽니다.',
    'Platte nicht angeschlossen':
        '드라이브가 연결되지 않음',
    'kein Ordner gewählt':
        '선택한 폴더 없음',
    'Platz wird gemessen …':
        '공간을 측정하는 중 …',
    '{n} mit Marke':
        '표시 있음 {n}개',
    'älteste {date}':
        '가장 오래됨 {date}',
    '{size} frei':
        '{size} 남음',
    '1 Aufnahme':
        '녹화 1개',
    '{n} Aufnahmen':
        '녹화 {n}개',
    'Abspielen':
        '재생',
    'Alle Aufnahmen':
        '모든 녹화',
    'Aufnahme fehlt: {file}':
        '녹화 없음: {file}',
    'Aufnahme gelöscht: {file}':
        '녹화 삭제됨: {file}',
    'Aufnahme löschen':
        '녹화 삭제',
    'Aufnahme nicht gelöscht ({error}): {file}':
        '녹화가 삭제되지 않았습니다({error}): {file}',
    'Aufnahme wird behalten: {file}':
        '녹화를 보관합니다: {file}',
    'Aufnahme wird nicht mehr behalten: {file}':
        '녹화를 더 이상 보관하지 않습니다: {file}',
    'Aufnahme-Laufwerk nicht angeschlossen.':
        '녹화 드라이브가 연결되지 않았습니다.',
    'Aufnahmeordner öffnen':
        '녹화 폴더 열기',
    'Behalten':
        '보관',
    'Beschädigt':
        '손상됨',
    'Datei':
        '파일',
    'Einschalten unter Einstellungen → Aufnahmen.':
        '설정 → 녹화에서 켜세요.',
    'Im Explorer zeigen':
        '탐색기에서 보기',
    'Keine Marken – F8 während der Runde setzt eine.':
        '표시 없음 – 라운드 중 F8을 누르면 설정됩니다.',
    'Marken: {list}':
        '표시: {list}',
    'Mit Marke':
        '표시 있음',
    'Nicht mehr behalten':
        '보관 해제',
    'Noch kein Aufnahmeordner gewählt.':
        '아직 선택한 녹화 폴더가 없습니다.',
    'fehlt':
        '없음',
    '{file} von der Platte löschen?':
        '드라이브에서 {file}을(를) 삭제할까요?',
    'Spielt die markierte Aufnahme im Standard-Videoplayer ab.':
        '선택한 녹화를 기본 동영상 플레이어로 재생합니다.',
    'Öffnet den Explorer mit der markierten Datei.':
        '선택한 파일이 선택된 상태로 탐색기를 엽니다.',
    'Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal drücken hebt es auf.':
        '보관한 녹화는 드라이브 공간이 필요할 때 정리 기능이 절대 삭제하지 않습니다. 다시 누르면 되돌립니다.',
    'Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.':
        '선택한 녹화(와 사전 녹화)를 확인 후 드라이브에서 삭제합니다.',
    'Öffnet den Aufnahmeordner im Explorer.':
        '탐색기에서 녹화 폴더를 엽니다.',
    'Farming-Runden im Unterordner „Farming“ ablegen':
        '파밍 라운드를 ‘Farming’ 하위 폴더에 저장',
    'Runden, die das Programm als Farming erkennt (Crossplay aus oder die Farming-Region), landen im Unterordner „Farming“ des Aufnahmeordners statt zwischen den normalen Runden. Clips gehen immer in den Ordner „Clips“.':
        '프로그램이 파밍으로 인식한 라운드(크로스플레이 꺼짐 또는 파밍 지역)는 일반 라운드와 섞이지 않고 녹화 폴더의 ‘Farming’ 하위 폴더에 저장됩니다. 클립은 항상 ‘Clips’ 폴더에 저장됩니다.',
    'Crossplay-Anzeige nicht lesbar – die Runde zählt nicht als Farming (Ausschnitt in debug/lobby).':
        '크로스플레이 표시를 읽을 수 없음 – 이 라운드는 파밍으로 집계되지 않습니다(debug/lobby에 잘라낸 이미지).',
    'Rolle für {n} Runden auf {role} geändert.':
        '라운드 {n}개의 역할이 {role}(으)로 바뀌었습니다.',
    '{n} Runden aus der Statistik löschen?':
        '라운드 {n}개를 통계에서 삭제할까요?',
    '{n} Runden gelöscht.':
        '라운드 {n}개가 삭제되었습니다.',
    '{n} Runden zählen jetzt als Farming-Runden.':
        '라운드 {n}개가 이제 파밍 라운드로 집계됩니다.',
    '{n} Runden zählen wieder als normale Runden.':
        '라운드 {n}개가 다시 일반 라운드로 집계됩니다.',
    'Clip bearbeiten …':
        '클립 편집 …',
    'Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.':
        '선택한 녹화의 클립 편집기를 엽니다: 미리 보기, 표시가 있는 타임라인, 시작/끝 설정, 편집 결과를 MP4로 ‘Clips’ 폴더에 저장.',
    'Clip bearbeiten – {name}':
        '클립 편집 – {name}',
    "Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)": "빠르게(전체 녹화는 재인코딩 없이, 줄인 부분은 정확하게 자름)",
    'Genau (Bild neu kodiert, dauert etwas)':
        '정확하게(화면 재인코딩, 시간이 조금 걸림)',
    '5 Sekunden vor (Shift+→)':
        '5초 앞으로(Shift+→)',
    '5 Sekunden zurück (Shift+←)':
        '5초 뒤로(Shift+←)',
    '▶ Abspielen':
        '▶ 재생',
    '⏸ Pause':
        '⏸ 일시 정지',
    'Abspielen / Pause (Leertaste)':
        '재생 / 일시 정지(스페이스 바)',
    'Start setzen':
        '시작 설정',
    'Ende setzen':
        '끝 설정',
    'Der Clip beginnt am Abspielkopf (Taste I).':
        '클립이 재생 헤드에서 시작합니다(I 키).',
    'Der Clip endet am Abspielkopf (Taste O).':
        '클립이 재생 헤드에서 끝납니다(O 키).',
    'Zur Marke ▸':
        '표시로 ▸',
    'Marken (F8)':
        '표시(F8)',
    'Clip um Marke':
        '표시 주변 클립',
    'Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der nächsten am Abspielkopf) und endet {after} s danach.':
        '클립이 선택한 표시(선택하지 않으면 재생 헤드에서 가장 가까운 표시) {before}초 전에 시작해 {after}초 후에 끝납니다.',
    'Springt zur nächsten F8-Marke (Taste M).':
        '다음 F8 표시로 이동합니다(M 키).',
    'Clip: {start} – {end} ({length} s)':
        '클립: {start} – {end}({length}초)',
    'Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows).':
        '미리 보기와 함께 녹화의 소리를 재생합니다(Windows).',
    'Ton im Clip':
        '클립의 소리',
    'Abspielkopf hierher':
        '재생 헤드를 여기로',
    'Als Custom Game':
        '사용자 지정 게임으로',
    'Als Killer-Runde':
        '살인마 라운드로',
    'Als Survivor-Runde':
        '생존자 라운드로',
    'Ausblenden':
        '숨기기',
    'Bild':
        '이미지',
    'Clip beginnt hier':
        '여기서 클립 시작',
    'Clip endet hier':
        '여기서 클립 끝',
    'Dunkle Fläche dahinter':
        '뒤에 어두운 영역',
    'Grösse zurücksetzen':
        '크기 초기화',
    'Standbild gespeichert: {file}':
        '정지 이미지 저장됨: {file}',
    'Standbild hier speichern':
        '여기서 정지 이미지 저장',
    'Standbild nicht gespeichert.':
        '정지 이미지가 저장되지 않았습니다.',
    '{n} Runden löschen':
        '라운드 {n}개 삭제',
    'Grosser Editor …':
        '큰 편집기 …',
    'Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle und allen Tasten.':
        '클립을 별도 창에서 엽니다 – 가리기, 소리 소스별 음량, 모든 단축키 포함.',
    'Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton.':
        'Discord 음성 채팅 – OBS 트랙 3. 끄기 = 클립에 Discord 소리 없음.',
    'Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird).':
        '마이크 – OBS 트랙 4(OBS가 녹음할 때만).',
    'Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen).':
        '클립에서 이 소스의 음량(100% = 녹음된 그대로).',
    'Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).':
        '오디오 트랙이 하나뿐입니다 – 믹싱하려면 OBS가 트랙 1–4로 녹화해야 합니다(설정 → 녹화).',
    'ohne Ton':
        '소리 없음',
    'Ton neu gemischt':
        '소리 다시 믹싱됨',
    'Clip speichern':
        '클립 저장',
    'Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen.':
        '편집 결과를 MP4로 녹화 옆 ‘Clips’ 폴더에 씁니다.',
    'Clips-Ordner öffnen':
        '클립 폴더 열기',
    'Öffnet den Ordner „Clips“ im Explorer.':
        '탐색기에서 ‘Clips’ 폴더를 엽니다.',
    'Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau.':
        '파일을 읽을 수 없거나 ffmpeg가 없습니다 – 미리 보기 없음.',
    'Clips-Ordner nicht anlegbar: {error}':
        '클립 폴더를 만들 수 없습니다: {error}',
    'Schreibe {file} …':
        '{file} 쓰는 중 …',
    'Clip gespeichert: {file}':
        '클립 저장됨: {file}',
    'Clip nicht gespeichert: {why}':
        '클립이 저장되지 않았습니다: {why}',
    '(Sofort-Clip)':
        '(즉석 클립)',
    'Aufnahme schon am Ladebildschirm starten':
        '로딩 화면에서 녹화 시작',
    'Aufnahme-Laufwerk nicht angeschlossen':
        '녹화 드라이브가 연결되지 않음',
    'Clip':
        '클립',
    'DBD':
        'DBD',
    'Discord':
        'Discord',
    'F8 speichert die letzten Sekunden als Sofort-Clip':
        'F8로 마지막 몇 초를 즉석 클립으로 저장',
    'Kein Sofort-Clip: {why}':
        '즉석 클립 없음: {why}',
    'Ladebildschirm vorbei – das Match beginnt.':
        '로딩 화면 끝 – 매치가 시작됩니다.',
    'Mikrofon':
        '마이크',
    'Spiel':
        '게임',
    'Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner':
        '녹화 중 – 로딩 화면부터, 맵 배너를 기다리는 중',
    'Nimmt die Runde auf (seit dem Ladebildschirm)':
        '라운드 녹화 중(로딩 화면부터)',
    'OBS hat den Puffer nicht gespeichert':
        'OBS가 버퍼를 저장하지 않았습니다',
    'Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}':
        '즉석 클립을 잘라내지 못했습니다 – 버퍼 전체를 보관했습니다: {file}',
    'YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand.':
        'YouTube: 버퍼 전체는 자동으로 업로드되지 않으며 직접 올릴 수만 있습니다.',
    'Clip nicht geschnitten':
        '클립을 잘라내지 못함',
    'Der ganze Puffer ist behalten: {file}':
        '버퍼 전체를 보관했습니다: {file}',
    'Sofort-Clip gespeichert ({n} s): {file}':
        '즉석 클립 저장됨({n}초): {file}',
    'Ton in OBS einstellen, sobald DBD startet:':
        'DBD가 시작되면 바로 OBS의 소리 설정:',
    'Ton in OBS nicht eingestellt: {error}':
        'OBS의 소리가 설정되지 않았습니다: {error}',
    'OBS bereit – Runden werden aufgenommen. {problem}':
        'OBS 준비됨 – 라운드가 녹화됩니다. {problem}',
    'Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)':
        '클립 편집기에서 소리를 믹싱하려면 OBS에서: 설정 → 출력 → 출력 방식 ‘고급’ → 녹화 탭 → 오디오 트랙 1–5 체크(1 전체, 2 게임, 3 Discord, 4 마이크, 5 배경)',
    'Jede Tonquelle auf eine eigene OBS-Tonspur':
        '각 소리 소스를 별도 OBS 트랙에',
    'Sofort-Clip (F8) mit Ton von:':
        '즉석 클립(F8)에 포함할 소리:',
    'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.':
        'Medal처럼: 프로그램이 OBS의 모든 소리 소스를 트랙 1(전체 – 어떤 플레이어에서도 재생)과 각자의 트랙에 할당합니다: DBD만 2, Discord 3, 마이크 4, OBS의 다른 모든 소리 소스(예: Spotify, 브라우저) 5 = 배경. Windows 데스크톱 소리에는 DBD와 Discord도 들어 있으므로 트랙 1에만 둡니다. 클립 편집기에서 각 소스를 켜고 끄고 음량을 설정하며, 저장할 때 ffmpeg가 믹싱합니다. OBS는 출력 방식 ‘고급’에서 오디오 트랙 1–5를 체크했을 때만 트랙을 씁니다(MKV 또는 MP4, FLV 제외). 프로그램은 DBD가 시작될 때 이를 확인해 알려 주지만 OBS 프로필은 바꾸지 않습니다. 끄기 = 트랙은 OBS에서 설정한 그대로.',
    'Nur der Ton von DBD im Sofort-Clip.':
        '즉석 클립에 DBD의 소리만.',
    'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '녹화 또는 즉석 클립에 Discord(음성 채팅)의 소리. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.',
    'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '마이크 – OBS의 ‘마이크/보조’ 소스, 또는 즉석 클립의 해당 트랙. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.',
    'Stimmen in der Aufnahme':
        '녹화에 담기는 목소리',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        '녹화에는 Discord, 마이크, 데스크톱 소리를 통해 다른 사람의 목소리도 들릴 수 있습니다. 미리 알려 주고, 통화에 참여한 모두가 동의할 때만 녹화하세요. 많은 지역에서 이는 의무입니다. 즉석 클립(F8)과 YouTube 업로드도 마찬가지입니다.',
    'Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Discord를 다시 빼려면: OBS가 소리 소스마다 별도 트랙에 기록하는 경우, 클립 편집기에서 Discord를 끄고 다시 저장하세요 – 새 파일에는 Discord가 없습니다. 녹화와 즉석 클립 자체에는 소리가 남습니다. YouTube로 보낼 소리는 설정 → 연결 → YouTube에서 정합니다.',
    'Ändern: Einstellungen → Aufnahmen.':
        '변경: 설정 → 녹화.',
    'Nur den hörbaren Ton hochladen':
        '들리는 소리만 업로드',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.':
        '통화에 참여한 모든 사람이 녹화에 동의해야 합니다 – 오디오 트랙을 최대 하나만 업로드합니다. Discord와 마이크는 클립에 선택했을 때, 라운드는 즉석 클립용으로 선택했을 때 들어 있습니다.',
    'für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)':
        '소리 소스가 선택되지 않았습니다(설정 → 녹화 → \'즉석 클립(F8)에 포함할 소리\')',
    'bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch':
        '이 클립의 첫 번째 오디오 트랙에 선택한 소스만 들어 있는지 확실하지 않습니다. \'들리는 소리만 업로드\'를 해제하면 모든 오디오 트랙과 함께 업로드됩니다',
    'die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        '이 녹화에서는 선택한 소리 소스를 분리할 수 없습니다. \'들리는 소리만 업로드\'를 해제하면 모든 오디오 트랙과 함께 업로드됩니다',
    'ffmpeg fehlt':
        'ffmpeg가 없습니다',
    'die Datei lässt sich nicht lesen':
        '파일을 읽을 수 없습니다',
    'die Kopie mit nur einer Tonspur ist nicht gelungen':
        '오디오 트랙이 하나뿐인 사본을 만들지 못했습니다',
    'der Ordner für die Kopie ist nicht benutzbar':
        '사본용 폴더를 사용할 수 없습니다',
    'zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur':
        '{drive}에 오디오 트랙이 하나뿐인 사본을 만들 공간이 부족합니다',
    'YouTube: bereitet den Upload vor (nur eine Tonspur)':
        'YouTube: 업로드 준비 중 (오디오 트랙 하나만)',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all ihren Tonspuren, auch Discord und Mikrofon.':
        '통화에 참여한 모든 사람이 녹화에 동의해야 합니다 – 파일은 Discord와 마이크를 포함한 모든 오디오 트랙과 함께 업로드됩니다.',
    'Hintergrund':
        '배경',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.':
        'OBS에 자체 소리 소스가 있는 다른 프로그램(예: Spotify, 브라우저) – OBS 트랙 5. Windows 데스크톱 소리에는 DBD와 Discord도 들어 있어 트랙 1에만 있습니다.',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.':
        '즉석 클립에 OBS에 자체 소리 소스가 있는 다른 프로그램(예: Spotify, 브라우저)의 소리 – OBS 트랙 5.',
    'Tonquelle angelegt: {name}':
        '소리 소스 생성됨: {name}',
    'Farming-Aufnahmen löschen nach':
        '파밍 녹화 삭제 기간',
    'nie':
        '안 함',
    '{n} Tagen':
        '{n}일',
    'Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}':
        '오래된 파밍 녹화 삭제됨({days}일보다 오래됨): {n}',
    '{name} – keine Quelle':
        '{name} – 소스 없음',
    '{name} – in OBS aus':
        '{name} – OBS에서 꺼짐',
    'In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf Spur 5.':
        '이 녹화에는 OBS 배경 소스가 없었습니다. Spotify, 브라우저 등은 OBS에서 프로그램마다 애플리케이션 오디오 캡처를 추가하세요 – 프로그램이 트랙 5에 배치합니다.',
    'Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen ausgeschaltet.':
        '이 녹화를 할 때 설정 → 녹화에서 이 소리 소스가 꺼져 있었습니다.',
    'Tonquelle {name} hört jetzt auf {exe}':
        '소리 소스 {name}이(가) 이제 {exe}을(를) 듣습니다',
    'Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}':
        '게임/Discord/마이크 대신 트랙 5(배경)에: {names}',
    'Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.':
        '녹화 전체에서 트랙 {n}에 아무 소리도 들리지 않습니다.',
    'Tonquelle zur Szene „{scene}“ hinzugefügt: {name}':
        '장면 ‘{scene}’에 소리 소스 추가됨: {name}',
    'Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        '장면 ‘{scene}’에서 소리 소스 다시 표시됨: {name}',
    '{name} (Spur {n})':
        '{name}(트랙 {n})',
    'Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        '이 녹화에서 무음: {names} – OBS가 아무것도 녹음하지 않았습니다. OBS에서 확인하세요: 녹화 중인 장면에 소스가 있는지, 음소거되지 않았는지, 트랙이 체크되었는지.',
    '{name} – still':
        '{name} – 무음',
    'Nur der Ton von Dead by Daylight – OBS-Spur 2.':
        'Dead by Daylight의 소리만 – OBS 트랙 2.',
    'Match nicht gestartet':
        '매치 시작 안 됨',
    'Unbekannte Map':
        '알 수 없는 맵',
    'Wiederholungspuffer in OBS läuft nicht':
        'OBS 리플레이 버퍼가 실행 중이 아닙니다',
    'Übriger Desktop-Ton':
        '기타 데스크톱 소리',
    'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8은 OBS 리플레이 버퍼를 저장하고 마지막 몇 초를 MP4로 ‘Clips’ 폴더에 넣습니다 – 화면은 재인코딩 없이, 몇 초면 끝납니다. 트랙 1은 아래에서 선택한 소리 믹스(어디서나 재생)이고, 그 뒤에 클립 편집기용 버퍼 자체 트랙이 있습니다. OBS에서 리플레이 버퍼를 설정해야 합니다. F8은 라운드 녹화에 표시도 설정합니다.',
    'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.':
        '프로그램이 현재 OBS 장면에 DBD와 Discord용 애플리케이션 오디오 캡처를 하나씩 만들고(한 번), 선택에 따라 소리 소스를 음소거하거나 해제합니다 – DBD가 시작될 때와 여기서 바꿀 때마다, 라운드 중에도. 캡처는 OBS가 하며 프로그램은 DBD를 건드리지 않습니다. OBS 28 이상이 필요합니다.',
    'Ton des Spiels in der Aufnahme.':
        '녹화에 게임 소리.',
    'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'PC에서 들리는 모든 소리(음악, 브라우저, 시스템 소리, Discord 포함) – OBS의 ‘데스크톱 오디오’ 소스. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.',
    'Als Farming markieren':
        '파밍으로 표시',
    'Grund':
        '이유',
    'Ist Farming':
        '파밍임',
    'Kein Farming':
        '파밍 아님',
    'Alle als Farming':
        '모두 파밍으로',
    'Alle ignorieren':
        '모두 무시',
    'Custom Game, laut Stats-Seite öffentlich':
        '사용자 지정 게임, 통계 페이지에서는 공개',
    'kurze Serie, gleicher Gegner':
        '짧은 연속 라운드, 같은 상대',
    '{n} Runden bleiben normale Runden (kein Farming).':
        '라운드 {n}개는 일반 라운드로 남습니다(파밍 아님).',
    'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.':
        '목록의 모든 라운드를 파밍 라운드로 표시합니다(먼저 묻습니다) – 각각 ‘파밍임’을 누르는 것과 같습니다.',
    'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.':
        '목록의 어떤 라운드도 다시 제안하지 않습니다 – 그대로 유지됩니다.',
    'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.':
        '목록에서 선택한 라운드는 파밍 라운드입니다(더 이상 사용자 지정 게임 아님). 녹화는 ‘Farming’ 폴더로 옮겨집니다. 되돌리기: ‘최근 라운드’의 ‘파밍 켜기/끄기’.',
    'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.':
        '목록에서 선택한 라운드는 일반 라운드입니다 – 그대로 유지되며 다시 제안되지 않습니다.',
    'Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB.':
        'Discord: Nitro 없이 10MB, Nitro Basic 50MB, Nitro 500MB.',
    'Format':
        '형식',
    'Für Discord (passt unter die Zielgrösse)':
        'Discord용(목표 크기 이하로 맞춤)',
    'Gespeichert: {file} ({mb} MB)':
        '저장됨: {file}({mb}MB)',
    'Ignorieren':
        '무시',
    'Runden nicht geändert: {error}':
        '라운드가 바뀌지 않았습니다: {error}',
    'Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück.':
        '클립 부분만 재생한 후 시작 지점으로 돌아갑니다.',
    'Zeigt den zuletzt gespeicherten Clip im Explorer.':
        '마지막으로 저장한 클립을 탐색기에서 보여 줍니다.',
    '{n} Runden als Farming markiert.':
        '라운드 {n}개를 파밍으로 표시했습니다.',
    '{n} Runden als Farming-Runden markieren?':
        '라운드 {n}개를 파밍 라운드로 표시할까요?',
    '{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.':
        '라운드 {n}개가 파밍처럼 보입니다: {reasons}. 최근: {map}, {when}.',
    '{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 so erkannt)':
        '사용자 지정 게임으로 저장되었지만 통계 페이지에서는 공개 매치 {n}개(1.5.5 이전에 그렇게 읽음)',
    '{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter':
        '같은 캐릭터를 상대로 연속된 짧은 라운드(최대 {min}분) {n}개',
    '{n} mit allen vier Punktekategorien voll':
        '점수 카테고리 4개가 모두 가득 찬 라운드 {n}개',
    'alle vier Punktekategorien voll':
        '점수 카테고리 4개 모두 가득 참',
    'Farming?':
        '파밍?',
    'Runden sehen nach Farming aus':
        '파밍처럼 보이는 라운드',
    'Farming prüfen …':
        '파밍 확인 …',
    'Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming aussehen – dort markieren oder ignorieren.':
        '이 라운드들이 왜 파밍처럼 보이는지 설명하는 줄과 함께 통계 개요를 엽니다 – 거기서 표시하거나 무시하세요.',
    'etwa {mb} MB':
        '약 {mb}MB',
    'wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB':
        '{h}p {fps}fps, ≈ {kbps}kbit/s, {mb}MB 이하가 됩니다',
    '≤ {n} MB':
        '≤ {n}MB',
    '▶ Clip ansehen':
        '▶ 클립 보기',
    'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.':
        '이 라운드를 모두 파밍 라운드로 표시합니다(더 이상 사용자 지정 게임 아님). 녹화는 ‘Farming’ 폴더로 옮겨집니다. 하나씩 되돌리기: ‘최근 라운드’의 ‘파밍 켜기/끄기’.',
    'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.':
        '이 라운드를 다시 제안하지 않습니다 – 그대로 유지됩니다.',
    'Alle':
        '전체',
    'BP/h':
        'BP/시',
    'BP/h mit Wartezeit':
        '대기 포함 BP/시',
    'Bloodpoints':
        '블러드포인트',
    'Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; „Farming ausblenden“ rechnet hier ohne Farming-Runden.':
        '통계 페이지의 블러드포인트. BP/시 = 매치 시간당. 대기 포함 = 매치와 검색을 합친 시간당. 파밍만으로 얻은 것은 ‘파밍’ 탭에 있으며, ‘파밍 숨기기’를 켜면 여기서 파밍 라운드가 제외됩니다.',
    'Bloodpoints pro Stunde':
        '시간당 블러드포인트',
    'Summe':
        '합계',
    'mit Wartezeit {bp}':
        '대기 포함 {bp}',
    'Rekorde':
        '기록',
    'Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. Eine Sitzung endet nach 45 Minuten ohne Runde.':
        '연속 기록은 통계 페이지 결과가 있는 라운드를 시간 순서로 셉니다 – ‘현재’는 선택한 범위의 최신 라운드들의 연속 기록입니다. 최고의 주는 결과가 있는 라운드 {n}개부터. 세션은 라운드 없이 45분이 지나면 끝납니다.',
    'Noch keine Runden in dieser Auswahl.':
        '이 선택에는 아직 라운드가 없습니다.',
    'aktuell {n}':
        '현재 {n}',
    'zuletzt {date}':
        '마지막 {date}',
    'Ø {kills} Kills · {n} Runden als {killer}':
        'Ø {kills}처치 · {killer}(으)로 {n}라운드',
    '{share} entkommen · {n} Runden gegen {killer}':
        '{share} 탈출 · {killer} 상대로 {n}라운드',
    'Entkommen-Serie {n}':
        '탈출 연속 {n}',
    'Entkommen-Serie':
        '탈출 연속',
    'Beste Woche als Killer':
        '살인마 최고의 주',
    'ab {date} · {n} Runden':
        '{date}부터 · {n}라운드',
    'ab {n} Killer-Runden in einer Woche':
        '한 주에 살인마 라운드 {n}개부터',
    'Beste Woche als Survivor':
        '생존자 최고의 주',
    'ab {n} Survivor-Runden in einer Woche':
        '한 주에 생존자 라운드 {n}개부터',
    'Meiste Runden an einem Tag':
        '하루 최다 라운드',
    'Längste Sitzung':
        '최장 세션',
    'Längste Runde':
        '최장 라운드',
    'Auch Lobby, Suche und Menü anzeigen':
        '로비, 검색, 메뉴도 표시',
    'In der Lobby':
        '로비에 있음',
    'Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.':
        '끄기 = 상태가 라운드 중에만 표시됩니다. 켜기 = DBD 실행 중 ‘매치 검색 중’, ‘로비에 있음’, ‘메뉴에 있음’도 표시됩니다.',
    'Ø pro Runde':
        '라운드당 평균',
    'BP/h im Match':
        '매치 중 BP/시',
    'Spielzeit laut Stats-Seite':
        '통계 페이지 기준 플레이 시간',
    'Match und Suche zusammen':
        '매치와 검색 합산',
    'Beste Runde':
        '최고 라운드',
    'Ø BP als Killer':
        '살인마 평균 BP',
    'Ø BP als Survivor':
        '생존자 평균 BP',
    '{when}: Ø {bp} BP · {n} Runden · Summe {sum}':
        '{when}: 평균 {bp} BP · {n}라운드 · 합계 {sum}',
    'Ø Bloodpoints pro Runde {per}':
        '라운드당 평균 블러드포인트 {per}',
    'Keine Runden mit Bloodpoints in dieser Auswahl.':
        '이 선택에는 블러드포인트가 있는 라운드가 없습니다.',
    'Verpixelt':
        '픽셀화',
    'Verwischt':
        '흐리게',
    'Schwarz':
        '검은색',
    'Zensieren':
        '가리기',
    'Beim Speichern anwenden':
        '저장할 때 적용',
    'Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das Bild neu kodiert, auch im Format „Schnell“).':
        '저장된 클립에서 상자 부분이 가려집니다(이를 위해 ‘빠르게’ 형식에서도 화면이 재인코딩됨).',
    'Kasten zeichnen':
        '상자 그리기',
    'Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        '화면에서 영역을 끌어 지정하세요. 상자는 옮길 수 있고 테두리를 끌어 크기를 바꿀 수 있습니다. 다시 누르면 도구가 끝납니다.',
    'Namen links unten':
        '왼쪽 아래 이름',
    'Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        'DBD가 생존자 이름을 표시하는 곳(게임 화면 왼쪽 아래)에 상자를 놓습니다 – 필요하면 옮기세요.',
    'Kasten entfernen':
        '상자 제거',
    'Entfernt den markierten Kasten (Taste Entf).':
        '선택한 상자를 제거합니다(Del 키).',
    'Alle entfernen':
        '모두 제거',
    'Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ lässt dich einen aufziehen.':
        '아직 상자가 없습니다. ‘이름’은 생존자 이름 위에 상자를 놓고, ‘상자 그리기’로 직접 끌어 만들 수 있습니다.',
    '{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.':
        '상자 {n}개 – 끌기 = 이동, 테두리 끌기 = 크기, 클릭 = 선택.',
    '{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.':
        '상자 {n}개 기억됨 – 다음 클립에도 적용됩니다.',
    'mit Zensur neu kodiert (wie „Genau“)':
        '가리기를 위해 재인코딩됨(‘정확하게’처럼)',
    'Retusche (aus der Umgebung übermalt)':
        '리터치(주변으로 덧칠)',
    'Spotify':
        'Spotify',
    '„Als nächstes“ aus Spotify in der Musikkarte zeigen':
        '음악 카드에 Spotify의 ‘다음 곡’ 표시',
    'Client-ID':
        '클라이언트 ID',
    'Developer-Dashboard öffnen':
        '개발자 대시보드 열기',
    'Mit Spotify verbinden':
        'Spotify에 연결',
    'Spotify-Verbindung trennen':
        'Spotify 연결 해제',
    'Spotify: öffne die Anmeldung im Browser …':
        'Spotify: 브라우저에서 로그인을 여는 중 …',
    'YouTube':
        'YouTube',
    'Privat':
        '비공개',
    'Nicht gelistet':
        '일부 공개',
    'Öffentlich':
        '공개',
    'Client-Secret':
        '클라이언트 보안 비밀',
    'Sichtbarkeit':
        '공개 범위',
    'Clips automatisch auf YouTube hochladen':
        '클립을 YouTube에 자동 업로드',
    'Google Cloud Console öffnen':
        'Google Cloud 콘솔 열기',
    'Client-Datei laden …':
        '클라이언트 파일 불러오기 …',
    'Client-Datei laden':
        '클라이언트 파일 불러오기',
    'Client-Datei von Google laden':
        'Google 클라이언트 파일 불러오기',
    'Das ist keine Client-Datei von Google ({error}).':
        'Google 클라이언트 파일이 아닙니다({error}).',
    'YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.':
        'YouTube: {file}에서 클라이언트 ID와 클라이언트 보안 비밀을 가져왔습니다 – 이제 ‘YouTube에 연결’을 클릭하세요.',
    'YouTube: Client-Daten aus {file} übernommen.':
        'YouTube: {file}에서 클라이언트 데이터를 가져왔습니다.',
    'Datei zu gross':
        '파일이 너무 큼',
    'nicht lesbar: {error}':
        '읽을 수 없음: {error}',
    'kein JSON: {error}':
        'JSON이 아님: {error}',
    'kein JSON-Objekt':
        'JSON 객체가 아님',
    'OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen':
        '‘웹 애플리케이션’ 유형의 OAuth 클라이언트 – Cloud 콘솔에서 ‘데스크톱 앱’ 유형으로 만드세요',
    'kein Abschnitt „installed“':
        '‘installed’ 섹션 없음',
    'Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com':
        '클라이언트 ID가 없거나 .apps.googleusercontent.com으로 끝나지 않음',
    'Client-Secret fehlt':
        '클라이언트 보안 비밀 없음',
    'Mit YouTube verbinden':
        'YouTube에 연결',
    '{n} warten, bis ihr Aufnahmeordner wieder gewählt ist':
        '{n}개는 해당 녹화 폴더를 다시 선택할 때까지 대기',
    'Uploads anderer Ordner herausnehmen …':
        '다른 폴더의 업로드 빼기 …',
    'Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die Dateien selbst bleiben.':
        '이 업로드는 다른 녹화 폴더에 속하며, 그 폴더를 다시 선택할 때까지 대기합니다. 확인 후 모두 대기열에서 뺍니다. 파일 자체는 남습니다.',
    'Uploads anderer Ordner':
        '다른 폴더의 업로드',
    '{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? Die Dateien selbst bleiben, wo sie sind.':
        '업로드 {n}개가 해당 녹화 폴더를 다시 선택할 때까지 대기 중입니다.\n\n모두 대기열에서 뺄까요? 파일 자체는 그대로 남습니다.',
    'Herausnehmen':
        '빼기',
    'YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.':
        'YouTube: 다른 폴더의 업로드 {n}개를 대기열에서 뺐습니다.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder in der Warteschlange.':
        'YouTube: 아직 저장되지 않았습니다. 그 전에 Fog Scout가 종료되면 다음 시작 때 다시 대기열에 있습니다.',
    'dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner':
        '같은 파일이 다른 녹화 폴더에서 이미 대기 중입니다',
    'YouTube-Verbindung trennen':
        'YouTube 연결 해제',
    'Auf YouTube hochladen':
        'YouTube에 업로드',
    'YouTube-Link kopieren':
        'YouTube 링크 복사',
    'Auf YouTube öffnen':
        'YouTube에서 열기',
    'YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen.':
        'YouTube: 클라이언트 ID(…apps.googleusercontent.com)와 클라이언트 보안 비밀을 입력하세요.',
    'YouTube: öffne die Anmeldung im Browser …':
        'YouTube: 브라우저에서 로그인을 여는 중 …',
    'Hochgeladen: {file}':
        '업로드됨: {file}',
    'YouTube: nicht hochgeladen – {file}: {why}':
        'YouTube: 업로드되지 않음 – {file}: {why}',
    'YouTube: in die Warteschlange – {file}':
        'YouTube: 대기열에 추가됨 – {file}',
    'YouTube-Link kopiert.':
        'YouTube 링크 복사됨.',
    'Clip: {what}':
        '클립: {what}',
    'Dauer {d}':
        '길이 {d}',
    'Aufgenommen mit Fog Scout':
        'Fog Scout로 녹화함',
    'keine Upload-Sitzung erhalten':
        '업로드 세션을 받지 못함',
    'Antwort ohne Video-ID':
        '동영상 ID가 없는 응답',
    'nicht angemeldet':
        '로그인되지 않음',
    'Datei nicht gefunden':
        '파일을 찾을 수 없음',
    'Aufnahmeordner nicht da':
        '녹화 폴더 없음',
    'YouTube: aus':
        'YouTube: 꺼짐',
    'YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken.':
        'YouTube: 연결되지 않음 – ‘YouTube에 연결’을 클릭하세요.',
    'Mit YouTube verbunden – du kannst dieses Fenster schliessen.':
        'YouTube에 연결되었습니다 – 이 창을 닫아도 됩니다.',
    'Google hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Google이 로그인을 거부했습니다 – 이 창을 닫아도 됩니다.',
    'YouTube: Anmeldung nicht möglich – {error}':
        'YouTube: 로그인할 수 없음 – {error}',
    'YouTube: Browser nicht geöffnet – {error}':
        'YouTube: 브라우저가 열리지 않음 – {error}',
    'YouTube: Anmeldung abgelehnt ({error})':
        'YouTube: 로그인 거부됨({error})',
    'YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als „Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen.':
        'YouTube: Google이 영구 토큰을 주지 않았습니다 – Cloud 콘솔에서 OAuth 클라이언트를 ‘데스크톱 앱’으로 만들고 동의 화면을 게시하세요.',
    'YouTube: verbunden':
        'YouTube: 연결됨',
    'YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: 로그인 만료 – ‘YouTube에 연결’을 한 번 더 클릭하세요.',
    'YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind':
        'YouTube: {n}개 대기 중 – 로비와 라운드가 끝날 때까지 대기',
    'YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, neuer Versuch ab {when}':
        'YouTube: {n}개 대기 중 – 채널의 일일 업로드 한도에 도달했습니다. {when}에 다시 시도',
    'YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}':
        'YouTube: {n}개 대기 중 – 일일 할당량 소진, {when}에 계속',
    'YouTube: lädt hoch ({pct} %)':
        'YouTube: 업로드 중({pct}%)',
    'YouTube: hochgeladen':
        'YouTube: 업로드됨',
    'YouTube: hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: 업로드되었지만 재생목록에는 추가되지 않음 – {why}',
    'YouTube: nicht hochgeladen – {why}':
        'YouTube: 업로드되지 않음 – {why}',
    'YouTube: hochgeladen – {file}':
        'YouTube: 업로드됨 – {file}',
    'YouTube: {error} – neuer Versuch in {s} s':
        'YouTube: {error} – {s}초 후 다시 시도',
    'YouTube: {n} in der Warteschlange – {why}':
        'YouTube: {n}개 대기 중 – {why}',
    'Uploads in Playlists einsortieren':
        '업로드를 재생목록으로 분류',
    'Playlists laden':
        '재생목록 불러오기',
    'Clips in':
        '클립 저장 위치',
    'Runden in':
        '라운드 저장 위치',
    'YouTube: lade Playlists …':
        'YouTube: 재생목록을 불러오는 중 …',
    'YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken.':
        'YouTube: 먼저 ‘업로드를 재생목록으로 분류’를 체크하세요.',
    'YouTube: {n} Playlists geladen – im Kasten auswählen':
        'YouTube: 재생목록 {n}개를 불러왔습니다 – 상자에서 고르세요',
    'YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen':
        'YouTube: 채널에 재생목록이 없습니다 – 먼저 YouTube에서 만드세요',
    'YouTube: Playlists nicht geladen – {why}':
        'YouTube: 재생목록을 불러오지 못함 – {why}',
    'YouTube: {file} in die Playlist einsortiert':
        'YouTube: {file}을(를) 재생목록에 추가함',
    'YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: {file}은(는) 업로드되었지만 재생목록에는 추가되지 않음 – {why}',
    'Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken':
        '권한 없음 – ‘YouTube에 연결’을 한 번 더 클릭하세요',
    'YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.':
        'YouTube: 연결됨 – 재생목록을 쓰려면 ‘YouTube에 연결’을 한 번 더 클릭하세요.',
    'Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur Playlists auflisten und Video einsortieren.':
        '업로드 후 모든 동영상이 선택한 재생목록에 들어갑니다 – 클립과 라운드를 따로, 둘이 같아도 됩니다. ‘동영상 업로드’ 대신 Google의 ‘YouTube 계정 관리’ 권한이 필요합니다: 체크한 후 ‘YouTube에 연결’을 한 번 더 클릭하세요. 프로그램은 이 권한을 재생목록 나열과 동영상 추가에만 씁니다.',
    'Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue Playlists legst du auf YouTube an und lädst die Liste danach neu.':
        'YouTube에서 재생목록 목록을 가져와(1단위) 두 선택 상자에 넣습니다. 새 재생목록은 YouTube에서 만든 후 목록을 다시 불러오세요.',
    'YouTube: Fehler – {error}':
        'YouTube: 오류 – {error}',
    'Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.':
        '새 클립(F8과 편집기에서)은 모두 대기열에 들어가며, 로비나 라운드 중이 아닐 때 바로 채널에 올라갑니다 – 공개 범위는 오른쪽 설정, 기본값은 비공개. 라운드는 요청할 때만 업로드됩니다(녹화에서 오른쪽 클릭). Google은 하루 100개의 업로드를 허용하며, 채널에 자체 일일 한도가 있을 수 있습니다. 나머지는 다음 날까지 기다립니다. 파일은 디스크에 남습니다. ‘이름 가리기’가 켜져 있으면 생존자 목록, 위쪽 가운데의 이름, 내 상자를 가린 사본만 업로드됩니다. 사본은 DBD가 종료되어 있는 동안 만들어집니다.',
    'Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, „YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID und -Secret hier einfügen.':
        '브라우저에서 Google Cloud 콘솔의 사용자 인증 정보 페이지를 엽니다: 프로젝트를 만들고, ‘YouTube Data API v3’를 사용 설정하고, OAuth 클라이언트 ‘데스크톱 앱’을 만든 후 클라이언트 ID와 보안 비밀을 여기에 붙여 넣으세요.',
    'Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt sich der Zugriff ebenfalls entfernen.':
        '이 PC에서 Google 동의를 삭제합니다. 대기열은 다시 연결할 때까지 기다립니다. Google 계정의 보안 → 서드 파티 앱에서도 액세스를 제거할 수 있습니다.',
    'Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent reicht; der Link erscheint danach im Rechtsklick-Menü.':
        '선택한 파일을 YouTube 대기열에 넣습니다(공개 범위는 설정대로, 기본값은 비공개). 로비나 라운드 중이 아니고 일일 할당량이 허락하면 바로 업로드되며, 그 후 오른쪽 클릭 메뉴에 링크가 나타납니다.',
    'Spotify: Client-ID sieht falsch aus – erwartet werden 32 Zeichen aus 0–9 und a–f (Dashboard → deine App → Settings → Basic Information → Client ID).':
        'Spotify: 클라이언트 ID가 잘못된 것 같습니다 – 0–9와 a–f로 된 32자여야 합니다(대시보드 → 내 앱 → Settings → Basic Information → Client ID).',
    'ALS NÄCHSTES':
        '다음 곡',
    'Unter dem Lied':
        '곡 아래',
    'Rechts neben dem Lied':
        '곡 오른쪽',
    'Als nächstes':
        '다음 곡',
    'Anzahl Titel':
        '표시할 곡 수',
    'Die Liste kommt aus Spotify – einrichten unter Einstellungen → Verbindungen → Spotify.':
        '목록은 Spotify에서 가져옵니다 – 설정 → 연결 → Spotify에서 설정하세요.',
    'Spotify: aus':
        'Spotify: 꺼짐',
    'Spotify: Client-ID fehlt – im Developer-Dashboard anlegen und hier eintragen.':
        'Spotify: 클라이언트 ID 없음 – 개발자 대시보드에서 만들어 여기에 입력하세요.',
    'Spotify: nicht verbunden – „Mit Spotify verbinden“ klicken.':
        'Spotify: 연결되지 않음 – ‘Spotify에 연결’을 클릭하세요.',
    'Spotify: Anmeldung im Browser offen – dort bei Spotify anmelden und zustimmen …':
        'Spotify: 브라우저에 로그인이 열렸습니다 – 거기서 Spotify에 로그인하고 동의하세요 …',
    'Spotify: Port {port} ist belegt – Anmeldung nicht möglich.':
        'Spotify: 포트 {port}이(가) 사용 중입니다 – 로그인할 수 없습니다.',
    'Spotify: Browser konnte nicht geöffnet werden ({error})':
        'Spotify: 브라우저를 열 수 없습니다({error})',
    'Spotify: Anmeldung fehlgeschlagen ({error})':
        'Spotify: 로그인 실패({error})',
    'Spotify: Anmeldung abgelehnt ({error})':
        'Spotify: 로그인 거부됨({error})',
    'Spotify: keine Antwort vom Browser – Anmeldung abgebrochen.':
        'Spotify: 브라우저에서 응답 없음 – 로그인이 취소되었습니다.',
    'Spotify: verbunden':
        'Spotify: 연결됨',
    'Spotify: Anmeldung abgelaufen – bitte neu verbinden.':
        'Spotify: 로그인 만료 – 다시 연결하세요.',
    'Spotify: kein Zugriff ({error}) – ist dein Spotify-Konto in der Developer-App unter „User Management“ eingetragen?':
        'Spotify: 액세스 없음({error}) – Spotify 계정이 개발자 앱의 ‘User Management’에 등록되어 있나요?',
    'Spotify: Fehler – {error}':
        'Spotify: 오류 – {error}',
    'Spotify: Kontingent der Developer-App aufgebraucht – „Als nächstes“ pausiert bis {time}.':
        'Spotify: 개발자 앱의 할당량이 소진되었습니다 – {time}까지 ‘다음 곡’이 일시 중지됩니다.',
    'keine Antwort mit Token':
        '토큰이 있는 응답 없음',
    'Mit Spotify verbunden – du kannst dieses Fenster schliessen.':
        'Spotify에 연결되었습니다 – 이 창을 닫아도 됩니다.',
    'Spotify hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Spotify가 로그인을 거부했습니다 – 이 창을 닫아도 됩니다.',
    'Die nächsten Titel deiner Spotify-Warteschlange unter oder neben dem laufenden Lied. Braucht eine eigene App im Spotify-Developer-Dashboard (Client-ID) und einmal die Anmeldung im Browser; nur solange Spotify spielt.':
        '현재 곡 아래나 옆에 Spotify 대기열의 다음 곡들을 표시합니다. Spotify 개발자 대시보드에 직접 만든 앱(클라이언트 ID)과 브라우저에서 한 번의 로그인이 필요합니다. Spotify가 재생 중일 때만.',
    'Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie unten angegeben eintragen, die Client-ID kopieren und links einfügen.':
        '브라우저에서 developer.spotify.com/dashboard를 엽니다: ‘Create app’, 아래에 표시된 리디렉션 URI를 입력하고, 클라이언트 ID를 복사해 왼쪽에 붙여 넣으세요.',
    'Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst lässt sich die App unter Konto → Apps ebenfalls entfernen.':
        '이 PC에서 Spotify 동의를 삭제합니다. 목록이 사라집니다. Spotify 자체에서도 계정 → 앱에서 앱을 제거할 수 있습니다.',
    'Alle Arten':
        '모든 종류',
    'Art':
        '종류',
    'Clip abspielen':
        '클립 재생',
    'Clip im Editor öffnen …':
        '편집기에서 클립 열기 …',
    'Im Editor öffnen …':
        '편집기에서 열기 …',
    'Datei kopieren (zum Einfügen)':
        '파일 복사(붙여 넣기용)',
    'Zur Runde springen':
        '라운드로 이동',
    'Farming-Runde':
        '파밍 라운드',
    'Datei fehlt: {file}':
        '파일 없음: {file}',
    '{file} kopiert – mit Strg+V z. B. in Discord einfügen.':
        '{file} 복사됨 – Ctrl+V로 붙여 넣으세요(예: Discord에서).',
    'Die Aufnahme dieser Runde gibt es nicht mehr.':
        '이 라운드의 녹화가 없습니다.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start.':
        'ffmpeg 없음(imageio-ffmpeg 패키지) – start.bat이 다음 시작 때 설치합니다.',
    'Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, zensieren, Ton mischen. Gespeichert wird ein neuer Clip, der alte bleibt.':
        '선택한 클립(F8 즉석 클립 포함)을 클립 편집기에서 엽니다: 자르기, 가리기, 소리 믹싱. 새 클립으로 저장하며 기존 클립은 유지됩니다.',
    'Clip fehlt: {file}':
        '클립 없음: {file}',
    'Keine Videodatei: {file}':
        '동영상 파일이 아닙니다: {file}',
    'Clip gelöscht: {file}':
        '클립 삭제됨: {file}',
    'Clip im Explorer zeigen':
        '탐색기에서 클립 보기',
    'Clip löschen':
        '클립 삭제',
    'Clip nicht gelöscht ({error}): {file}':
        '클립이 삭제되지 않았습니다({error}): {file}',
    'Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“.':
        '녹화 폴더 없음 – 클립은 녹화 폴더의 ‘Clips’ 폴더에 보관됩니다.',
    'Länge':
        '길이',
    'Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel.':
        '아직 클립 없음 – 라운드에서 ‘클립 편집 …’ 또는 게임에서 F8.',
    'Sofort-Clip':
        '즉석 클립',
    'Sofort-Clips (F8)':
        '즉석 클립(F8)',
    'Standbild':
        '정지 화면',
    'Standbilder':
        '정지 화면',
    '{n} von {total} Clips':
        '클립 {total}개 중 {n}개',
    'Spielt den markierten Clip im Standard-Player von Windows ab.':
        '선택한 클립을 Windows 기본 플레이어로 재생합니다.',
    'Öffnet den Explorer mit dem markierten Clip.':
        '선택한 클립으로 탐색기를 엽니다.',
    'Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm selbst angelegt hat.':
        '선택한 클립을 확인 후 드라이브에서 삭제합니다. 프로그램이 직접 만든 파일만.',
    'Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.':
        '녹화 옆의 ‘Clips’ 폴더를 탐색기에서 엽니다.',
    'Clips':
        '클립',
    'Graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        '여백의 회색 선 = 경계(꺼짐) – 끌면 켜집니다',
    'mit kurzer Meldung':
        '짧은 알림과 함께',
    'Clip wird gespeichert …':
        '클립 저장 중 …',
    'Die letzten {n} s aus dem Puffer von OBS':
        'OBS 버퍼의 마지막 {n}초',
    'Clip gespeichert':
        '클립 저장됨',
    '{n} s · im Tab Aufnahmen → Clips':
        '{n}초 · 녹화 → 클립 탭에 있음',
    'Kein Clip':
        '클립 없음',
    'Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; nimmt nie den Fokus.':
        '즉석 클립(F8)에 대해 오른쪽 아래에 작은 알림 창을 표시합니다 – ‘클립 저장 중 …’ 다음에 ‘클립 저장됨’ 또는 실패 이유. 게임 중에도 소리 없이 표시되며 포커스를 빼앗지 않습니다.',
    'Grenzen oben und unten in den schwarzen Balken':
        '검은 여백 위아래 경계',
    'Grenzen zurücksetzen':
        '경계 초기화',
    'Links und rechts gleich':
        '왼쪽과 오른쪽 동일하게',
    'In jedem schwarzen Balken (links und rechts) eine Linie oben und eine unten: Karte, Systemwerte, Heute und Musik bleiben dazwischen – z. B. frei für eine FPS-Anzeige oder Benachrichtigungen. Die Karte wird bei Bedarf kleiner.':
        '각 검은 여백(왼쪽과 오른쪽)의 위와 아래에 선 하나씩: 맵, 시스템 값, 오늘, 음악은 그 사이에 머뭅니다 – 예를 들어 FPS 카운터나 알림을 위한 공간을 남길 때. 필요하면 맵이 작아집니다.',
    'Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.':
        '선을 끌면 다른 여백의 같은 선도 함께 움직입니다.',
    'Setzt alle vier Linien auf 8 % vom Rand zurück.':
        '네 선을 모두 가장자리에서 8% 위치로 되돌립니다.',
    'Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.':
        '밝은 테두리가 있는 짙은 회색 바닥 – 게임 안에서도.',
    'Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken sichtbar. Gilt auch im Spiel.':
        '짙은 회색 바닥 – 검은 여백에서 맵 모양이 보입니다. 게임 안에서도.',
    'Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt auch im Spiel.':
        '라일락 테두리가 있는 짙은 라일락 – 원래 색에 가까움. 게임 안에서도.',
    'Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.':
        '어두운 테두리가 있는 투명한 바닥 – 게임 안에서도.',
    'Grau':
        '회색',
    'Grau mit Rand':
        '테두리 있는 회색',
    'Lila dunkel':
        '짙은 라일락',
    'Lila transparent':
        '반투명 라일락',
    'Lila Boden, halb durchsichtig – gilt auch im Spiel.':
        '반투명 라일락 바닥 – 게임 안에서도.',
    'Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe unsichtbar.':
        '중요: DBD의 설정 → 그래픽에서 화면 모드 ‘창 모드 전체 화면’을 선택하세요. 전용 전체 화면에서는 Windows가 게임 위에 창을 표시할 수 없어 맵이 보이지 않습니다.',
    # FSC-0025: the admin helper answers with its exit code; what each means
    'Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. Die hosts-Datei ist unverändert (Code {code}).':
        '프로그램과 도우미 프로그램이 서로 맞지 않습니다. Fog Scout를 종료하고 다시 시작하세요. hosts 파일은 변경되지 않았습니다(코드 {code}).',
    'Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert (Code {code}).':
        'Windows가 hosts 파일에 대한 접근을 거부했습니다(바이러스 백신?). 파일은 변경되지 않았습니다(코드 {code}).',
    'Die hosts-Datei wurde nicht gefunden (Code {code}).':
        'hosts 파일을 찾을 수 없습니다(코드 {code}).',
    'Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code}).':
        '다른 프로그램이 hosts 파일을 사용 중입니다. 파일은 변경되지 않았습니다(코드 {code}).',
    'Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert (Code {code}).':
        'hosts 파일의 백업을 만들지 못했습니다. hosts 파일은 변경되지 않았습니다(코드 {code}).',
    'Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code}).':
        '쓰기 전에 오류가 발생했습니다. hosts 파일은 변경되지 않았습니다(코드 {code}).',
    'Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code}).':
        '백업을 만들 수 없습니다: hosts 파일 옆에 {name}이(가) 있으며 일반 파일이 아닙니다. hosts 파일은 변경되지 않았습니다(코드 {code}).',
    'Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. Fog Scout hat nichts geschrieben (Code {code}).':
        '다른 프로그램이 방금 hosts 파일을 변경했습니다. 다시 적용하세요. Fog Scout는 아무것도 쓰지 않았습니다(코드 {code}).',
    'Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code}).':
        '쓰기가 중단되었습니다. hosts 파일이 일부 변경되었을 수 있습니다(코드 {code}).',
    'Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom Virenschutz oder einem anderen Programm (Code {code}).':
        'hosts 파일이 쓴 직후 다시 변경되었습니다. 바이러스 백신이나 다른 프로그램 때문일 수 있습니다(코드 {code}).',
    'Die hosts-Datei wurde geschrieben, liess sich danach aber nicht prüfen (Code {code}).':
        'hosts 파일을 썼지만 그 후 확인할 수 없었습니다(코드 {code}).',
    'Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code}).':
        '쓰기를 시작한 후 오류가 발생했습니다. hosts 파일의 상태가 불확실합니다(코드 {code}).',
    'Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert wurde, ist unklar.':
        '도우미 프로그램이 어떻게 끝났는지 확인할 수 없습니다. hosts 파일이 변경되었는지 불확실합니다.',
    'Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert wurde, ist unklar.':
        '도우미 프로그램이 예기치 않게 종료되었습니다(코드 {code}). hosts 파일이 변경되었는지 불확실합니다.',
    'Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.':
        '도우미 프로그램이 아직 작업 중입니다. 완료되면 결과가 여기에 표시됩니다.',
    'Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei gesperrt.':
        '허용: {names}.\n\n다른 모든 DBD 서버 지역은 Windows hosts 파일에서 차단됩니다.',
    'Windows fragt gleich nach Administratorrechten.':
        'Windows가 관리자 권한을 요청합니다.',
    'Aufbau der Match-Daten speichern':
        '매치 데이터 구조 저장',
    'Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das Programm zusätzlich auswerten könnte.':
        '유저스크립트가 매치 데이터의 구조를 다운로드 폴더에 한 번 저장하도록 통계 페이지를 엽니다: 필드 이름과 형식만, 값은 없음. 이를 통해 프로그램이 어떤 데이터를 더 쓸 수 있는지 알 수 있습니다.',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach „{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "브라우저에서 통계 페이지가 열립니다. 그러면 유저스크립트(버전 {n} 이상)가 ‘{file}’을(를) 다운로드 폴더에 저장합니다: 페이지가 보내는 필드의 이름과 종류만 – 값, 이름, ID는 없음. 프로그램은 이 파일을 읽지 않습니다. 어떤 필드를 더 가져올지 결정하도록 이 파일을 전달할 수 있습니다. 이전 유저스크립트: 먼저 ‘스크립트 설치’를 클릭하세요.",
    'Gegner':
        '상대',
    'Charakter':
        '캐릭터',
    'Begegnungen':
        '대면',
    'Geopfert':
        '희생됨',
    'Getötet':
        '처치됨',
    'Aufgegeben':
        '포기함',
    'Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen.':
        '통계 페이지 기준: 살인마일 때는 상대한 생존자와 그들의 매치 결과, 생존자일 때는 살인마와 내 매치 결과. ‘처치됨’ = 살인마가 직접 처치(예: 메멘토 모리), ‘포기함’에는 나간 매치도 포함됩니다. ‘깨끗한 Ø 처치’는 포기하거나 나간 생존자가 없는 매치만 셉니다. ‘파밍’ = 파밍 라운드에서의 대면으로, ‘대면’에서는 제외됩니다.',
    'Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.':
        '이 선택에는 아직 통계 페이지 데이터가 있는 라운드가 없습니다.',
    'Schnellste 4K':
        '가장 빠른 4K',
    '{n} von {total} Runden':
        '{total}라운드 중 {n}라운드',
    '{n} Survivor':
        '생존자 {n}명',
    'Ø Kills ohne Aufgaben':
        '깨끗한 Ø 처치',
    'OBS mit DBD starten, falls es noch nicht läuft':
        'OBS가 실행 중이 아니면 DBD와 함께 시작',
    'OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS를 시작했지만 연결할 수 없습니다 – OBS의 도구 → WebSocket 서버 설정에서 서버를 켜고 포트/비밀번호를 확인하세요. ({error})',
    'OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio).':
        'OBS를 찾을 수 없습니다 – OBS를 직접 시작하세요(Program Files\\obs-studio에서 찾았음).',
    'OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.':
        'OBS를 직접 시작하세요 – Fog Scout는 관리자 권한으로 실행 중이므로 이 권한으로 OBS를 시작하지 않습니다.',
    'OBS konnte nicht gestartet werden: {error}':
        'OBS를 시작할 수 없습니다: {error}',
    'OBS wird gestartet …':
        'OBS를 시작하는 중 …',
    'OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS가 열려 있지만 연결할 수 없습니다 – OBS의 도구 → WebSocket 서버 설정에서 서버를 켜고 포트/비밀번호를 확인하세요. ({error})',
    'Builds':
        '빌드',
    'Build (4 Perks)':
        '빌드(퍼크 4개)',
    'Perk':
        '퍼크',
    'Add-on':
        '애드온',
    'Opfergabe':
        '공물',
    'Kraft/Item':
        '능력/아이템',
    'ohne':
        '제외 시',
    'Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.':
        '결과: 킬러는 평균 킬, 생존자는 탈출 비율이며 옆은 그 항목이 없는 라운드의 같은 값입니다. 빌드와 퍽 조합은 {n}라운드부터. 엠블럼: 0(없음)~4(무지개), 만점 = {max}점.',
    'Event-Modus':
        '이벤트 모드',
    'keins':
        '없음',
    'Bronze':
        '브론즈',
    'Silber':
        '실버',
    'Gold':
        '골드',
    'Iri':
        '무지개',
    'Emblem':
        '엠블럼',
    'Ø Stufe':
        'Ø 등급',
    'Punktekategorie':
        '점수 카테고리',
    'Ø Punkte':
        'Ø 점수',
    'voll':
        '가득',
    'Killer-Wertung: {list}':
        '살인마 평가: {list}',
    "Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "이 선택에는 아직 로드아웃이 있는 매치가 없습니다 – 통계 페이지는 유저스크립트 버전 3부터 이를 보냅니다(설정 → 매치 데이터 → 공식 매치 데이터 → ‘스크립트 설치’).",
    'Alle Modi':
        '모든 모드',
    '„{name}“ nicht mehr als Farming-Gegner':
        '‘{name}’을(를) 더 이상 파밍 파트너로 두지 않음',
    '„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als Farming)':
        '‘{name}’을(를) 파밍 파트너로(이 캐릭터와의 라운드는 파밍으로 집계)',
    '„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; Aufnahmen bleiben, wo sie sind).':
        '‘{name}’은(는) 이제 파밍 파트너로 집계됩니다 – 라운드 {n}개가 파밍으로 집계됩니다(이전 라운드 포함, 녹화는 그대로 유지).',
    '„{name}“ gilt nicht mehr als Farming-Gegner.':
        '‘{name}’은(는) 더 이상 파밍 파트너로 집계되지 않습니다.',
    'Gegner & Builds':
        '상대 & 빌드',
    'Maps, Server & PC':
        '맵, 서버 & PC',
    'Bloodpoints & Farming':
        '블러드포인트 & 파밍',
    'Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen – oder Rechtsklick.':
        '녹화를 선택하세요: 재생, 클립 자르기, 보관, 삭제 – 또는 오른쪽 클릭.',
    'Clip markieren: abspielen, im Editor öffnen, löschen – oder Rechtsklick.':
        '클립을 선택하세요: 재생, 편집기에서 열기, 삭제 – 또는 오른쪽 클릭.',
    'Filter{count}':
        '필터{count}',
    'Filter zurücksetzen':
        '필터 초기화',
    'Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und „Farming ausblenden“.':
        '통계의 모든 필터를 ‘전체’로 되돌립니다 – 기간, 역할, 지역, 살인마, 맵, 모드, ‘파밍 숨기기’.',
    'Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie viele davon gerade filtern.':
        '지역, 살인마, 맵, 모드, ‘파밍 숨기기’를 표시하거나 숨깁니다. 숫자는 지금 그중 몇 개가 필터링 중인지 나타냅니다.',
    'Noch keine Runden gespeichert':
        '아직 저장된 라운드 없음',
    'Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        '라운드는 맵 배너부터 라운드 종료까지(1분 이상) 집계되며 여기에 자동으로 나타납니다. 처치, 탈출, 블러드포인트는 통계 페이지에서 가져옵니다 – 이를 위해 매치 데이터를 한 번 설정하세요.',
    'Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        '아직 녹화 없음 – OBS는 다음 맵 배너부터 녹화합니다. 라운드는 여기에, 클립(F8 또는 편집기에서)은 ‘클립’ 탭에 표시됩니다.',
    'Runden pro Tag – letzte {n} Tage':
        '일별 라운드 – 최근 {n}일',
    '{when}: {n} Runden ({k} Killer, {s} Survivor)':
        '{when}: {n}라운드(살인마 {k}, 생존자 {s})',
    '1 s ab Abspielkopf':
        '재생 헤드부터 1초',
    '10 s ab Abspielkopf':
        '재생 헤드부터 10초',
    '100 % = unverändert.':
        '100% = 변경 없음.',
    '3 s ab Abspielkopf':
        '재생 헤드부터 3초',
    '5 s ab Abspielkopf':
        '재생 헤드부터 5초',
    '9:16 (Hochformat)':
        '9:16(세로)',
    'Alle Bilder':
        '모든 이미지',
    'Alle Zeichnungen entfernen':
        '모든 그림 제거',
    'Alles zurücksetzen':
        '모두 초기화',
    'Anderen Ordner …':
        '다른 폴더 …',
    'Aufgenommen (F12)':
        '촬영(F12)',
    'Ausschnitt':
        '자르기',
    'Ausschnitt {w}×{h}':
        '자르기 {w}×{h}',
    'Bearbeitet':
        '편집됨',
    'Bearbeitete Bilder öffnen':
        '편집한 이미지 열기',
    'Bild bearbeiten – {name}':
        '이미지 편집 – {name}',
    'Bild bearbeiten …':
        '이미지 편집 …',
    'Bild gespeichert: {file}':
        '이미지 저장됨: {file}',
    'Bild im Explorer zeigen':
        '탐색기에서 이미지 보기',
    'Bild nicht gespeichert: {error}':
        '이미지가 저장되지 않았습니다: {error}',
    'Speichert …':
        '저장하는 중 …',
    'Bild nicht lesbar: {error}':
        '이미지를 읽을 수 없습니다: {error}',
    'Bild speichern':
        '이미지 저장',
    'Der Clip beginnt aus Schwarz und mit leisem Ton.':
        '클립이 검은 화면에서 시작하며 소리가 커집니다.',
    'Der Clip endet in Schwarz, der Ton wird leiser.':
        '클립이 검은 화면으로 끝나며 소리가 작아집니다.',
    'Dick':
        '굵게',
    'Dünn':
        '가늘게',
    'Eigener Ordner':
        '내 폴더',
    'Eigener Ordner nicht gefunden: {path}':
        '내 폴더를 찾을 수 없습니다: {path}',
    'Am Anfang einblenden':
        '페이드 인',
    'Am Ende ausblenden':
        '페이드 아웃',
    'Entfernt den markierten Kasten (Entf).':
        '선택한 상자를 제거합니다(Del).',
    'Entfernt die markierte Zeichnung (Entf).':
        '선택한 그림을 제거합니다(Del).',
    'Farbe':
        '색상',
    'Farbe zurücksetzen':
        '색상 초기화',
    'Frei':
        '자유',
    'Freihand':
        '자유 곡선',
    'GIF (ohne Ton, für Chats)':
        'GIF(소리 없음, 채팅용)',
    'GIF {h}p, {fps} Bilder/s, ohne Ton':
        'GIF {h}p, 초당 {fps}프레임, 소리 없음',
    'Helligkeit':
        '밝기',
    'Helligkeit, Kontrast und Sättigung auf 100 %.':
        '밝기, 대비, 채도를 100%로 되돌립니다.',
    'Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats).':
        'GIF의 높이 – 작을수록 파일이 작아집니다(Discord, 채팅).',
    'Im Bild einen Bereich aufziehen, der unkenntlich wird – Namen, Chat, Freundesliste. Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen.':
        '화면에서 읽을 수 없게 만들 영역을 끌어 지정하세요 – 이름, 채팅, 친구 목록. 상자는 옮길 수 있고 테두리를 끌어 크기를 바꿀 수 있습니다.',
    'Im Bild ziehen (Text: klicken). Eine Zeichnung anklicken markiert sie, ziehen verschiebt sie, am gestrichelten Rand ziehen ändert die Grösse, Entf löscht sie.':
        '화면에서 끌어 그리세요(텍스트: 클릭). 그림을 클릭하면 선택, 끌면 이동, 점선 테두리를 끌면 크기 변경, Del로 제거합니다.',
    'Immer':
        '항상',
    'In Zwischenablage':
        '클립보드로',
    'In die Zwischenablage kopiert – in Discord mit Strg+V einfügen.':
        '클립보드에 복사했습니다 – Discord에서 Ctrl+V로 붙여 넣으세요.',
    'Ohne schwarze Ränder':
        '검은 테두리 없음',
    'Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das Spielbild, „Kein Ausschnitt“ das ganze Bild.':
        '녹화에 검은 테두리가 있습니다: ‘검은 테두리 없음’은 게임 화면만, ‘자르지 않음’은 화면 전체를 저장합니다.',
    'Kein Ausschnitt':
        '자르지 않음',
    'Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, oder Steam speichert woanders („Anderen Ordner …“).':
        'DBD의 Steam 스크린샷 폴더를 찾을 수 없습니다 – 아직 F12 스크린샷이 없거나 Steam이 다른 곳에 저장합니다(‘다른 폴더 …’).',
    'Kontrast':
        '대비',
    'Kopiert das bearbeitete Bild – in Discord mit Strg+V einfügen (Strg+C).':
        '편집한 이미지를 복사합니다 – Discord에서 Ctrl+V로 붙여 넣으세요(Ctrl+C).',
    'Kreis':
        '타원',
    'Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen':
        'Space 재생 · ←/→ 1초 · Shift 5초 · Ctrl 1프레임 · I/O 시작/끝 · A 구간 · M 표시 · Home/End 처음/끝 · Del 상자/그림 제거 · Esc 닫기',
    'Letzten Schritt zurücknehmen (Strg+Z).':
        '마지막 단계를 실행 취소합니다(Ctrl+Z).',
    'Linie':
        '선',
    'Links und rechts tauschen.':
        '왼쪽과 오른쪽을 바꿉니다.',
    'Mittel':
        '보통',
    'Oben und unten tauschen.':
        '위와 아래를 바꿉니다.',
    'Ordner mit deinen Screenshots':
        '스크린샷 폴더',
    'Ordner nicht anlegbar: {error}':
        '폴더를 만들 수 없습니다: {error}',
    'PNG: verlustfrei · JPG: kleinere Datei.':
        'PNG: 무손실 · JPG: 더 작은 파일.',
    'Pfeil':
        '화살표',
    'Rahmen':
        '상자',
    'Rahmen bearbeiten':
        '프레임 편집',
    'Rahmen im Bild ziehen, verschieben, an den Ecken ändern.':
        '화면에서 프레임을 끌어 지정하고, 옮기고, 모서리로 바꾸세요.',
    'Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        '미리 보기에서 프레임을 옮기거나 모서리를 끌어 크기를 바꾸세요. 다시 누르면 도구가 끝납니다.',
    'Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen.':
        '화면에서 영역을 잘라냅니다 – YouTube Shorts와 TikTok용 9:16, Instagram용 1:1. 미리 보기에서 프레임을 옮기고 모서리를 끄세요.',
    'Screenshots':
        '스크린샷',
    'Sehr dick':
        '매우 굵게',
    'Seitenverhältnis des Ausschnitts; den Rahmen im Bild verschieben und an den Ecken ziehen.':
        '자르기의 화면 비율. 화면에서 프레임을 옮기고 모서리를 끄세요.',
    'Speichert eine bearbeitete Kopie in Fog Scouts Ordner – das Original (z. B. im Screenshot-Ordner von Steam) bleibt unverändert (Strg+S).':
        '편집한 사본을 Fog Scout 폴더에 저장합니다 – 원본(예: Steam 스크린샷 폴더)은 그대로 유지됩니다(Ctrl+S).',
    'Steam (F12)':
        'Steam(F12)',
    'Steam-Ordner verwenden':
        'Steam 폴더 사용',
    'Strg+Z rückgängig · Strg+Y wiederholen · Strg+C kopieren · Strg+S speichern · Entf Markiertes löschen · Esc schliessen':
        'Ctrl+Z 실행 취소 · Ctrl+Y 다시 실행 · Ctrl+C 복사 · Ctrl+S 저장 · Del 선택 항목 제거 · Esc 닫기',
    'Strichstärke bzw. Textgrösse.':
        '선 굵기 또는 텍스트 크기.',
    'Sättigung':
        '채도',
    'Tempo':
        '속도',
    'Text':
        '텍스트',
    'Text für das Text-Werkzeug':
        '텍스트 도구용 텍스트',
    'Um 90° gegen den Uhrzeigersinn drehen.':
        '시계 반대 방향으로 90° 회전합니다.',
    'Um 90° im Uhrzeigersinn drehen.':
        '시계 방향으로 90° 회전합니다.',
    'Verwirft alle Änderungen – das Original bleibt ohnehin unverändert.':
        '모든 변경을 버립니다 – 원본은 어차피 그대로 유지됩니다.',
    'Wie der Bereich unkenntlich wird.':
        '영역을 읽을 수 없게 만드는 방식.',
    'Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des Abspielkopfs. Gilt für neue und für die markierte Zeichnung.':
        '그림이 클립에 표시되는 시간 – 재생 헤드부터. 새 그림과 선택한 그림에 적용됩니다.',
    'Zeichnen':
        '그리기',
    'Zeichnung entfernen':
        '그림 제거',
    'Zeigt das zuletzt gespeicherte Bild im Explorer.':
        '마지막으로 저장한 이미지를 탐색기에서 보여 줍니다.',
    'Zurückgenommenen Schritt wiederholen (Strg+Y).':
        '실행 취소한 단계를 다시 실행합니다(Ctrl+Y).',
    'Zuschneiden':
        '자르기',
    'neu kodiert (wie „Genau“)':
        '재인코딩됨(‘정확하게’처럼)',
    'normal':
        '보통',
    '{n} Abschnitt(e), {length} s':
        '구간 {n}개, {length}초',
    '{w} × {h} Pixel · Original bleibt unverändert':
        '{w} × {h}픽셀 · 원본은 그대로 유지',
    '↶ Rückgängig':
        '↶ 실행 취소',
    '↷ Wiederholen':
        '↷ 다시 실행',
    '⇅ Kippen':
        '⇅ 상하 반전',
    '⇆ Spiegeln':
        '⇆ 좌우 반전',
    '⟲ Links drehen':
        '⟲ 왼쪽으로 회전',
    '⟳ Rechts drehen':
        '⟳ 오른쪽으로 회전',
    'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.':
        '선택한 이미지를 이미지 편집기에서 엽니다: 자르기, 회전, 화살표와 텍스트, 가리기, 색상 – 사본이 저장되고 원본은 유지됩니다.',
    'Zeigt die Bilddatei im Explorer.':
        '탐색기에서 이미지 파일을 보여 줍니다.',
    'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).':
        '편집한 이미지가 있는 폴더를 엽니다(녹화 옆의 Screenshots 또는 사진/Fog Scout).',
    'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.':
        '직접 지정한 폴더의 이미지를 표시합니다 – 예를 들어 Steam이 압축하지 않은 스크린샷을 다른 폴더에 저장할 때.',
    'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).':
        'Steam의 DBD 폴더의 스크린샷을 다시 표시합니다(게임에서 F12).',
    'Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im Explorer zeigen – Doppelklick öffnet den Editor.':
        '이미지를 클릭하세요: 편집(자르기, 그리기, 가리기), 탐색기에서 보기 – 더블 클릭하면 편집기가 열립니다.',
    'F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen.':
        '게임의 F12는 Steam의 스크린샷 키입니다. 프로그램은 Steam 폴더를 읽기만 합니다. 편집한 이미지는 녹화 옆 ‘Screenshots’ 폴더의 사본입니다.',
    '1 Bild':
        '이미지 1개',
    '{n} Bilder':
        '이미지 {n}개',
    '★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden':
        '★ 보관됨(정리되지 않음) · ⚑ 표시(라운드 중 F8) · ▶ YouTube에 있음 · 머리글 오른쪽 클릭: 열 표시/숨기기',
    'Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat':
        '편집기의 클립, 즉석 클립(F8), 정지 화면과 해당 라운드 · ▶ YouTube에 있음 · 프로그램이 직접 만든 파일만 삭제됩니다',
    'Status':
        '상태',
    'Schnell (ohne Neukodieren)':
        '빠르게(재인코딩 없음)',
    'Genau (neu kodiert)':
        '정확하게(재인코딩)',
    'Für Discord (Zielgrösse)':
        'Discord용(목표 크기)',
    'GIF (ohne Ton)':
        'GIF(소리 없음)',
    'Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als Video speichern.':
        'GIF는 최대 {limit}초인데 이 클립은 {seconds}초입니다 – 더 짧게 자르거나 동영상으로 저장하세요.',
    'eine Aufnahme wurde inzwischen ersetzt': '그사이에 녹화 파일이 바뀌었습니다',
    'beim Beenden abgebrochen':
        '프로그램이 종료되어 중지됨',
    'Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '업데이트 잠김: 아직 클립을 저장하는 중입니다. 끝난 후 ‘업데이트 후 다시 시작’을 다시 클릭하세요.',
    '(gerade {n})':
        '(현재 {n})',
    'Aufnahme gestartet':
        '녹화 시작됨',
    'Aufnahme läuft weiter':
        '녹화 재개됨',
    'Aufnahme läuft weiter.':
        '녹화가 재개되었습니다.',
    'Aufnahme pausieren/weiter':
        '녹화 일시 정지/재개',
    'Aufnahme pausiert':
        '녹화 일시 정지됨',
    'Aufnahme pausiert.':
        '녹화가 일시 정지되었습니다.',
    'Aufnahme starten':
        '녹화 시작',
    'Aufnahme starten/stoppen':
        '녹화 시작/중지',
    'Aufnahme stoppen':
        '녹화 중지',
    'Aufnahme von Hand gestartet.':
        '녹화를 직접 시작했습니다.',
    'Aufnahme wird beendet …':
        '녹화를 중지하는 중 …',
    'Aufnahme-Laufwerk fast voll – Aufnahme beendet':
        '녹화 드라이브가 거의 가득 참 – 녹화가 중지되었습니다',
    'Aufnahme-Laufwerk fast voll – nichts gestartet':
        '녹화 드라이브가 거의 가득 참 – 아무것도 시작하지 않았습니다',
    'Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet':
        '녹화 드라이브가 연결되지 않음 – 아무것도 시작하지 않았습니다',
    'Aufnahmen sind aus.':
        '녹화가 꺼져 있습니다.',
    'Ausgewogen':
        '균형',
    'Automatisch':
        '자동',
    'Bereit':
        '준비됨',
    'Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert.':
        '클립의 화면 높이 – 녹화보다 작으면 축소하며, 확대는 하지 않습니다.',
    'CPU (x264/x265)':
        'CPU(x264/x265)',
    'Clip speichern (F8)':
        '클립 저장(F8)',
    "Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s – in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.":
        '즉석 클립(F8)은 {clip}초로 설정되어 있지만 OBS 리플레이 버퍼는 {buf}초만 담습니다 – OBS에서: 설정 → 출력 → 리플레이 버퍼 → 최대 리플레이 시간.',
    'Die Datei erscheint im Tab Aufnahmen':
        '파일은 녹화 탭에 나타납니다',
    'Es läuft schon eine Aufnahme':
        '이미 녹화가 진행 중입니다',
    'H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel kleiner, braucht aber einen neueren Player.':
        'H.264는 어디서나 재생됩니다. HEVC(H.265)는 같은 품질에서 약 1/3 작지만 최신 플레이어가 필요합니다.',
    'Hoch':
        '높음',
    'Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen.':
        '선택한 녹화 폴더 없음 – 설정 → 녹화.',
    'Keine Aufnahme':
        '녹화 없음',
    'Keine Aufnahme läuft':
        '진행 중인 녹화 없음',
    'Keine Aufnahme läuft.':
        '진행 중인 녹화가 없습니다.',
    'Kodiere {file} … ({how}, dauert etwas)':
        '{file} 인코딩 중 … ({how}, 시간이 조금 걸림)',
    'Kodierung':
        '인코딩',
    'Marke setzen':
        '표시 설정',
    'Nimmt auf':
        '녹화 중',
    'Nimmt auf (von Hand gestartet)':
        '녹화 중(직접 시작)',
    'Nimmt die Runde in der laufenden Aufnahme auf':
        '진행 중인 녹화 안에서 라운드 녹화 중',
    'OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder Auflösung senken.':
        'OBS가 프레임을 건너뛰고 있습니다({total}개 중 {n}개, 인코더 과부하) – OBS에서 프리셋이나 해상도를 낮추세요.',
    'OBS nicht erreichbar':
        'OBS에 연결할 수 없음',
    'OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → Verbindungen → OBS → Verbindung testen). {why}':
        'OBS를 시작하고 WebSocket 서버를 켜고 포트/비밀번호를 확인하세요(설정 → 연결 → OBS → 연결 테스트). {why}',
    'OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).':
        'OBS가 렌더링 중 프레임을 놓치고 있습니다({total}개 중 {n}개, 그래픽 카드 사용량 높음).',
    'Pause':
        '일시 정지',
    'Pausiert':
        '일시 정지됨',
    'Schnell':
        '빠르게',
    'Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. Hoch: grösser, nahe am Original.':
        '빠르게: 더 작고 빠르지만 눈에 띄게 흐림. 균형: 이전과 같음. 높음: 더 크고 원본에 가까움.',
    'Stoppen mit demselben Hotkey oder im Tab Aufnahmen':
        '같은 단축키나 녹화 탭에서 중지하세요',
    'Warte auf OBS …':
        'OBS를 기다리는 중 …',
    'Wie aufgenommen':
        '녹화 그대로',
    'Wiederholungspuffer aus':
        '리플레이 버퍼 꺼짐',
    'Wiederholungspuffer in OBS nicht aktiviert':
        'OBS에서 리플레이 버퍼가 켜져 있지 않음',
    'Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; „Automatisch“ nimmt die erste, die geht.':
        '클립을 인코딩하는 장치: 그래픽 카드(NVENC, AMF, Quick Sync – 여기서 ffmpeg가 실제로 쓸 수 있을 때만)는 프로세서에 거의 부담을 주지 않습니다. ‘자동’은 처음으로 작동하는 것을 사용합니다.',
    'letzter Clip {file} (vor {age})':
        '마지막 클립 {file}({age} 전)',
    'Fortsetzen':
        '재개',
    'von Hand gestartet':
        '직접 시작함',
    'von OBS selbst gestartet':
        'OBS에서 직접 시작함',
    'Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den Aufnahmeordner.':
        '진행 중인 녹화를 지금 중지하고(라운드 종료 후 추가 녹화 없이) 녹화 폴더에 정리합니다.',
    'Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken bleiben an ihrer Stelle.':
        '진행 중인 녹화를 일시 정지합니다. ‘재개’를 누르면 같은 파일에 이어서 녹화합니다. 표시는 위치를 유지합니다.',
    'Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. Ohne Sofort-Clip.':
        '진행 중인 녹화에 이 순간을 기록합니다(⚑) – 나중에 클립 편집기가 여기로 이동합니다. 즉석 클립은 만들지 않습니다.',
    'Setzt die pausierte Aufnahme fort.':
        '일시 정지된 녹화를 이어서 합니다.',
    'Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.':
        '지금 녹화를 직접 시작합니다 – 라운드 밖에서도. 중지하거나 DBD를 닫을 때까지 계속되며, 맵 배너가 이름을 정합니다. 단축키 설정 가능.',
    'Wie F8: speichert die letzten Sekunden als Sofort-Clip (Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.':
        'F8처럼: 마지막 몇 초를 즉석 클립으로 저장하고(길이는 설정 → 녹화), 녹화가 진행 중이면 표시를 설정합니다.',
    '1 Eintrag':
        '항목 1개',
    '{n} Einträge':
        '항목 {n}개',
    '5 Sekunden vor (Shift+→).':
        '5초 앞으로(Shift+→).',
    '5 Sekunden zurück (Shift+←).':
        '5초 뒤로(Shift+←).',
    'Auf der Zeitleiste öffnen':
        '타임라인에서 열기',
    'Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s':
        '녹화 {start} – {end} · 타임라인 {at}부터 · {length}초',
    'Bibliothek':
        '라이브러리',
    'Bibliothek ein-/ausblenden.':
        '라이브러리 표시/숨기기.',
    'Clip entfernt – die Aufnahme bleibt, wie sie ist.':
        '클립 제거됨 – 녹화는 그대로 유지됩니다.',
    'Clip geteilt – jetzt {n} Clips.':
        '클립 분할됨 – 이제 클립 {n}개.',
    'Clip {n} von {total}':
        '클립 {n}/{total}',
    'Den ganzen Schnitt einpassen (Strg+0).':
        '편집 전체를 맞춤(Ctrl+0).',
    'Der Clip unter dem Abspielkopf beginnt hier (Taste I).':
        '재생 헤드 아래 클립이 여기서 시작합니다(I 키).',
    'Der Clip unter dem Abspielkopf endet hier (Taste O).':
        '재생 헤드 아래 클립이 여기서 끝납니다(O 키).',
    'Diese Aufnahme ist schon auf der Zeitleiste.':
        '이 녹화는 이미 타임라인에 있습니다.',
    'Ein Bild vor (Strg+→); → eine Sekunde.':
        '한 프레임 앞으로(Ctrl+→). →는 1초.',
    'Ein Bild zurück (Strg+←); ← eine Sekunde.':
        '한 프레임 뒤로(Ctrl+←). ←는 1초.',
    'Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt.':
        '선택한 클립을 타임라인에서 제거합니다(Del) – 녹화는 유지됩니다.',
    'Exportieren':
        '내보내기',
    'Fog Scout · Editor':
        'Fog Scout · 편집기',
    'Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze.':
        '여기서는 분할할 것이 없습니다 – 재생 헤드가 클립 가장자리에 있습니다.',
    'Hier teilen':
        '여기서 분할',
    'Inspector ein-/ausblenden.':
        '인스펙터 표시/숨기기.',
    'Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        '녹화 없음 – OBS 녹화와 클립이 여기에 나타나며, ‘가져오기’로 다른 동영상 파일을 불러올 수 있습니다.',
    'Keine Clips auf der Zeitleiste.':
        '타임라인에 클립이 없습니다.',
    'Kürzeste zuerst':
        '짧은 순',
    'Lautstärke der Vorschau (nicht des Clips).':
        '미리 보기의 음량(클립의 음량 아님).',
    '? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export':
        '? 모든 단축키 · Space 재생 · ←/→ 1초 · Shift 5초 · Ctrl 또는 ,/. 1프레임 · ↑/↓ 컷 · I/O 클립 시작/끝 · S 분할 · Del 삭제 · Ctrl+Z/Y 실행 취소/다시 실행 · F 전체 화면 · Ctrl+S 프로젝트 · Ctrl+E 내보내기',
    'Längste zuerst':
        '긴 순',
    'Löschen':
        '삭제',
    'Name A–Z':
        '이름 A–Z',
    'Name des Projekts – auch der Name des exportierten Clips.':
        '프로젝트 이름 – 내보낸 클립의 이름이기도 합니다.',
    'Neueste zuerst':
        '최신 순',
    'Pause (Leertaste)':
        '일시 정지(Space)',
    'Projekt':
        '프로젝트',
    'Projekt geladen: {name}':
        '프로젝트 불러옴: {name}',
    'Projekt gespeichert: {file}':
        '프로젝트 저장됨: {file}',
    'Rückgängig (Strg+Z).':
        '실행 취소(Ctrl+Z).',
    'Rückgängig.':
        '실행 취소됨.',
    'Sichtbar':
        '표시',
    'Sortierung der Bibliothek.':
        '라이브러리 정렬 순서.',
    'Spielt den ganzen Schnitt von vorn ab und springt danach zurück.':
        '편집 전체를 처음부터 재생한 후 다시 돌아갑니다.',
    'Standbild am Abspielkopf als PNG neben den Clips speichern.':
        '재생 헤드 위치의 정지 화면을 클립 옆에 PNG로 저장합니다.',
    'Stärke':
        '강도',
    'Teilen':
        '분할',
    'Teilt den Clip unter dem Abspielkopf in zwei (Taste S).':
        '재생 헤드 아래 클립을 둘로 나눕니다(S 키).',
    'Ton der Vorschau an/aus (Windows).':
        '미리 보기 소리 켜기/끄기(Windows).',
    'Videodatei importieren':
        '동영상 파일 가져오기',
    'Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie eine Aufnahme öffnen.':
        '동영상 파일을 가져옵니다 – 라이브러리에 나타나며 녹화처럼 열립니다.',
    'Videos':
        '동영상',
    'Vollbild – nur die Vorschau (F, Esc beendet).':
        '전체 화면 – 뷰어만(F, Esc로 종료).',
    'Wiederholen (Strg+Y).':
        '다시 실행(Ctrl+Y).',
    'Wiederholt.':
        '다시 실행됨.',
    'Zeitleiste':
        '타임라인',
    'Zeitleiste ein-/ausblenden.':
        '타임라인 표시/숨기기.',
    'Zeitleiste einpassen':
        '타임라인 맞춤',
    'Zeitleiste herauszoomen (−, Strg+Mausrad).':
        '타임라인 축소(−, Ctrl+휠).',
    'Zeitleiste hineinzoomen (+, Strg+Mausrad).':
        '타임라인 확대(+, Ctrl+휠).',
    'Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit.':
        '선택한 클립의 슬로 모션 또는 빨리 감기. 소리도 따라갑니다.',
    'Zum Anfang (Pos1).':
        '처음으로(Home).',
    'Zum Ende (Ende).':
        '끝으로(End).',
    '{at} liegt in keinem Clip der Zeitleiste.':
        '{at}은(는) 타임라인의 어떤 클립에도 없습니다.',
    '{n} Clip(s) · {length} s':
        '클립 {n}개 · {length}초',
    'Älteste zuerst':
        '오래된 순',
    'Öffnen aus der Bibliothek ist hier nicht verfügbar.':
        '여기서는 라이브러리에서 열 수 없습니다.',
    'Fehler in {step} – siehe Log.':
        '{step} 오류 – 로그를 참조하세요.',
    'Strg+{n}':
        'Ctrl+{n}',
    'Tastenkürzel':
        '단축키',
    'Schliessen (? oder Esc)':
        '닫기(? 또는 Esc)',
    'Wiedergabe':
        '재생',
    'Werkzeuge':
        '도구',
    'Leertaste':
        '스페이스',
    'Abspielen / Anhalten':
        '재생 / 일시 정지',
    '1 Sekunde zurück / vor':
        '1초 뒤로 / 앞으로',
    'Shift+← / →':
        'Shift+← / →',
    '5 Sekunden zurück / vor':
        '5초 뒤로 / 앞으로',
    'Strg+← / →  ·  , / .':
        'Ctrl+← / →  ·  , / .',
    '1 Bild zurück / vor':
        '1프레임 뒤로 / 앞으로',
    'Pos1 / Ende':
        'Home / End',
    'Zum Anfang / zum Schluss':
        '처음으로 / 끝으로',
    'Zur nächsten Marke':
        '다음 표시로',
    'Untertitel {a}–{b}.':
        '자막 {a}–{b}.',
    '{file} wartet – {n} Export(e) davor.':
        '{file} 대기 중 – 앞에 내보내기 {n}개.',
    'Kodiere {file} …':
        '{file} 인코딩 중 …',
    'Titel & Vorschaubild':
        '제목 & 썸네일',
    '{ki} fragt: {question}':
        '{ki}의 질문: {question}',
    'Deine Antwort …':
        '답변 …',
    'Name der Vorlage':
        '템플릿 이름',
    'Als Vorlage speichern':
        '템플릿으로 저장',
    'Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen.':
        '방금 한 단계들(가리기 상자 제외)을 템플릿으로 보관합니다 – 시간은 처음 또는 끝 기준이므로 다른 길이에도 맞습니다.',
    'Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, kostenlos; erst „Übernehmen“ ändert den Schnitt.':
        '이 편집에 템플릿의 단계를 제안합니다 – {ki} 없이, 무료. ‘적용’을 눌러야 편집이 바뀝니다.',
    'Vorlage löschen':
        '템플릿 삭제',
    'Entfernt die gewählte Vorlage.':
        '선택한 템플릿을 제거합니다.',
    'Bitte einen Namen für die Vorlage eingeben.':
        '템플릿 이름을 입력하세요.',
    'Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu).':
        '템플릿으로 쓸 수 있는 것이 없습니다(가리기 상자는 포함되지 않음).',
    'Vorlage „{name}“ gespeichert.':
        '템플릿 ‘{name}’ 저장됨.',
    'Vorlage „{name}“':
        '템플릿 ‘{name}’',
    'Vorlage „{name}“ gelöscht.':
        '템플릿 ‘{name}’ 삭제됨.',
    'Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts wird hochgeladen.':
        '‘내보내기 확인’과 같은 정지 화면 8개를 {ki}에게 보냅니다. {ki}가 가장 좋은 썸네일을 고르고 제목을 제안합니다. 제목은 직접 가져가고 썸네일은 ‘Clips’에 이미지로만 저장됩니다 – 아무것도 업로드되지 않습니다.',
    '{ki} sucht unter {n} Standbildern ein Vorschaubild …':
        '{ki}가 정지 화면 {n}개 중에서 썸네일을 고르는 중 …',
    'Als Short-Titel: „{title}“':
        '쇼츠 제목으로: ‘{title}’',
    'Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für YouTube kopierst du ihn selbst.':
        '이 제목을 쇼츠 제목으로 사용합니다(한 번에 실행 취소 가능). YouTube에는 직접 복사하세요.',
    'Vorschaubild bei {at} speichern':
        '{at}의 썸네일 저장',
    'Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im Export, mit dem Titel. Hochgeladen wird nichts.':
        '이 정지 화면을 원래 크기의 PNG로 ‘Clips’에 저장합니다 – 내보내기처럼 가려지고 제목 포함. 아무것도 업로드되지 않습니다.',
    'Short-Titel übernommen.':
        '쇼츠 제목을 사용했습니다.',
    'Vorschaubild':
        '썸네일',
    'Export prüfen':
        '내보내기 확인',
    'Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf einen Fund springt hin und schlägt einen Zensurkasten vor.':
        '완성된 편집의 정지 화면 8개(내보내기처럼 잘리고 가린 영역은 가려짐)를 {ki}에게 보냅니다. {ki}가 아직 읽을 수 있는 이름이나 채팅, 그 밖에 이대로 공유하면 안 되는 것을 알려 줍니다. 결과를 클릭하면 그 위치로 이동하고 가리기 상자를 제안합니다.',
    '{ki} prüft {n} Standbilder des fertigen Schnitts …':
        '{ki}가 완성된 편집의 정지 화면 {n}개를 확인하는 중 …',
    '{n} von {m} Standbildern geprüft.':
        '정지 화면 {m}개 중 {n}개를 확인했습니다.',
    '{ki} hat nichts gefunden, das so nicht geteilt werden sollte.':
        '{ki}가 이대로 공유하면 안 되는 것을 찾지 못했습니다.',
    'Springt hin und schlägt einen Zensurkasten für diese Stelle vor.':
        '그 위치로 이동하고 이 지점에 가리기 상자를 제안합니다.',
    'Springt hin.':
        '그 위치로 이동합니다.',
    'Vorschlag bei {at} – „Übernehmen“ verdeckt die Stelle.':
        '{at}에 제안 – ‘적용’을 누르면 그 지점을 가립니다.',
    'Name lesbar':
        '이름이 보임',
    'Chat lesbar':
        '채팅이 보임',
    'Auffällig':
        '눈에 띔',
    'Text finden':
        '텍스트 찾기',
    'Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert.':
        '재생 헤드 위치의 화면에서 텍스트(이름, 채팅)를 찾습니다 – 이 PC에서만, 아무것도 전송되지 않습니다. 찾은 것은 번호가 붙어 표시됩니다.',
    'Vorschläge übernehmen':
        '제안 적용',
    'Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum Rückgängigmachen).':
        '번호가 붙은 결과를 가리기 상자로 바꿉니다(한 번에 실행 취소 가능).',
    'Vorschläge verwerfen':
        '제안 버리기',
    '{ki}: nur Namen':
        '{ki}: 이름만',
    'Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die Namen oder Chat zeigen – die übrigen Vorschläge fallen weg.':
        '정지 화면(가린 영역은 가려진 채로)과 번호가 붙은 결과를 {ki}에게 보냅니다. {ki}는 이름이나 채팅이 보이는 번호만 알려 주고, 나머지 제안은 사라집니다.',
    'Die Texterkennung ist in dieser Installation nicht vorhanden.':
        '이 설치에서는 텍스트 인식을 사용할 수 없습니다.',
    'Suche Text im Bild …':
        '화면에서 텍스트를 찾는 중 …',
    'Das Bild liess sich nicht nach Text durchsuchen.':
        '화면에서 텍스트를 찾을 수 없었습니다.',
    'Kein Text gefunden, der nicht schon verdeckt ist.':
        '아직 가려지지 않은 텍스트를 찾지 못했습니다.',
    '{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.':
        '텍스트 위치 {n}곳 찾음 – ‘적용’을 누르면 가려집니다.',
    '{n} Kästen gesetzt.':
        '상자 {n}개 설정됨.',
    '{ki} sieht sich {n} Fundstellen an …':
        '{ki}가 결과 {n}개를 보는 중 …',
    '{ki} hält keine Fundstelle für einen Namen oder Chat.':
        '{ki}는 결과 중 이름이나 채팅이 없다고 판단했습니다.',
    '{n} Fundstellen zeigen laut {ki} Namen oder Chat.':
        '{ki}에 따르면 결과 {n}개에 이름이나 채팅이 보입니다.',
    'Kasten ab hier':
        '여기부터 상자',
    'Kasten bis hier':
        '여기까지 상자',
    'Kasten immer':
        '항상 상자',
    'Gilt ab hier':
        '여기부터 적용',
    'Gilt bis hier':
        '여기까지 적용',
    'Gilt immer':
        '항상 적용',
    'Datei …':
        '파일 …',
    'Wie unter „Format und Qualität“ eingestellt: {format}':
        '‘형식과 화질’에 설정된 대로: {format}',
    'zu lang (höchstens {limit} min)':
        '너무 김(최대 {limit}분)',
    'Schnell teilen':
        '빠른 공유',
    'Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor.':
        '이름을 가리고 소리를 고른 뒤 선택한 구간을 바로 여기서 내보냅니다. 큰 편집기가 필요 없습니다.',
    'Namen zensieren':
        '이름 가리기',
    'Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.':
        '클립의 상자를 가립니다. 아직 상자가 없으면 왼쪽 아래 생존자 이름에 하나를 놓습니다. 화면에서 끌면 이동하고, 테두리를 끌면 크기가 바뀌며, Del 키로 삭제합니다.',
    'Aus = der Clip hat keinen Ton.':
        '끔 = 클립에 소리가 없습니다.',
    '„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads.':
        '‘이름 가리기’가 켜져 있지만 이 클립에는 상자가 없습니다. 아무것도 내보내지 않았습니다. ‘가리지 않고 내보내기’를 누르면 꺼지며 YouTube 업로드에도 적용됩니다.',
    'Kasten auf die Namen setzen':
        '이름에 상자 놓기',
    'Ohne Zensur exportieren':
        '가리지 않고 내보내기',
    'Ton beim Abspielen':
        '재생할 때 소리',
    'Ton der Aufnahme':
        '녹화의 소리',
    'Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) werden danach hochgeladen. Exporte für Discord und GIFs nicht.':
        'YouTube 업로드가 켜져 있습니다. YouTube용, 쇼츠 또는 파일(“빠르게”, “정확하게”)로 내보낸 것은 이후 업로드됩니다. Discord용과 GIF는 업로드되지 않습니다.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.':
        '클립을 어디에 쓰나요? 선택에 따라 형식과 크기가 정해집니다.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts.':
        '클립을 어디에 쓰나요? 선택에 따라 형식과 크기가 정해집니다. 프로그램은 아무것도 보내지 않습니다.',
    'Exportieren wie zuletzt':
        '지난번처럼 내보내기',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen.':
        '클립을 어디에 쓰나요? 선택에 따라 형식과 크기가 정해집니다. Ctrl+E는 마지막 선택을 사용합니다. 클립은 녹화 옆의 ‘Clips’ 폴더에 저장됩니다.',
    'Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem Format, das hier eingestellt ist.':
        '편집본을 여기에 설정된 형식의 클립으로 녹화 옆의 ‘Clips’ 폴더에 저장합니다.',
    'Kodiere {file} … {n} %':
        '{file} 인코딩 중 … {n}%',
    'Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.':
        '복사됨: {file} ({mb} MB) – 채팅에서 Ctrl+V로 붙여넣으세요. 클립보드 내용을 덮어썼습니다.',
    'Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.':
        '저장됨: {file} ({mb} MB) – 클립보드가 사용 중이라 복사하지 못했습니다.',
    'geteilt':
        '공유됨',
    'Geteilte ausblenden':
        '공유된 클립 숨기기',
    'An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das Schild „geteilt“ und bleiben im Ordner „Clips“.':
        '켜기: 편집기가 Discord용으로 내보낸 클립을 목록에서 뺍니다. ‘공유됨’ 표시가 붙으며 파일은 ‘Clips’ 폴더에 남습니다.',
    'vom letzten Mal':
        '지난번 상자',
    "Nur in diesem Clip löschen": "이 클립에서만 삭제",
    "Entfernen, auch für die nächsten Clips.": "제거합니다. 다음 클립에도 나타나지 않습니다.",
    'Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. Einmal verschoben gilt er für jedes Bildformat.':
        '기억된 상자 하나가 이전 버전에서 만들어졌습니다. 여기서 위치가 맞는지 확인하세요. 한 번 옮기면 모든 화면 비율에 적용됩니다.',
    'Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da.':
        '이 클립에서만 상자를 제거했습니다. 다음 클립에는 다시 나타납니다.',
    "Kasten entfernt, auch für die nächsten Clips.": "상자를 제거했습니다. 다음 클립에도 나타나지 않습니다.",
    'Art (alle Kästen)':
        '종류(모든 상자)',
    'Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein Name erst später erscheint.':
        '선택한 상자는 재생 헤드 위치의 화면부터만 적용됩니다 – 예를 들어 이름이 나중에야 나타날 때.',
    'Der markierte Kasten gilt nur bis zum Bild am Abspielkopf.':
        '선택한 상자는 재생 헤드 위치의 화면까지만 적용됩니다.',
    'Der markierte Kasten gilt wieder für die ganze Aufnahme.':
        '선택한 상자가 다시 녹화 전체에 적용됩니다.',
    'Kasten {n} gilt von {a} bis {b} der Aufnahme.':
        '상자 {n}은(는) 녹화의 {a}부터 {b}까지 적용됩니다.',
    'Kasten {n} gilt für die ganze Aufnahme.':
        '상자 {n}은(는) 녹화 전체에 적용됩니다.',
    'Am Anfang der Aufnahme gibt es kein „bis hier“.':
        '녹화 시작 지점에는 ‘여기까지’가 없습니다.',
    '{n} davon nur zeitweise.':
        '그중 {n}개는 일정 시간만.',
    'Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4':
        '뒤로 / 정지 / 재생 – L을 다시 누르면 ×2, ×4',
    'Vollbild an / aus':
        '전체 화면 켜기 / 끄기',
    'Clip beginnt / endet am Abspielkopf':
        '재생 헤드에서 클립 시작 / 끝',
    'S oder Strg+B':
        'S 또는 Ctrl+B',
    'Clip am Abspielkopf teilen':
        '재생 헤드에서 클립 분할',
    'Entf':
        'Del',
    "Markierten Clip oder Bereich löschen": "선택한 클립 또는 구간 삭제",
    'Hinein- / herauszoomen':
        '확대 / 축소',
    'Strg+0':
        'Ctrl+0',
    'Ganze Zeitleiste zeigen':
        '타임라인 전체 보기',
    'Auswählen':
        '선택',
    'Bildausschnitt':
        '자르기',
    'Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie':
        '취소, 도구 종료 또는 선택 해제 – 절대 닫지 않음',
    'Strg+W':
        'Ctrl+W',
    'Editor schliessen':
        '편집기 닫기',
    'Abgebrochen.':
        '취소됨.',
    'Esc schliesst den Editor nicht – schliessen mit × oder Strg+W.':
        'Esc로는 편집기가 닫히지 않습니다 – × 또는 Ctrl+W로 닫으세요.',
    'Strg+Z / Strg+Y':
        'Ctrl+Z / Ctrl+Y',
    'Rückgängig / Wiederholen':
        '실행 취소 / 다시 실행',
    'Strg+S':
        'Ctrl+S',
    'Projekt speichern':
        '프로젝트 저장',
    'Strg+E':
        'Ctrl+E',
    'Diese Übersicht ein / aus':
        '이 개요 켜기 / 끄기',
    'In der Statistik zeigen':
        '통계에서 보기',
    'Aufnahme dieser Runde öffnen':
        '이 라운드의 녹화 열기',
    'Runde markieren: Rolle, Farming, Killer oder Map korrigieren, löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme.':
        '라운드를 선택하세요: 역할, 파밍, 살인마, 맵 수정, 삭제 – 또는 오른쪽 클릭. 더블 클릭하면 녹화가 표시됩니다.',
    'OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben.':
        '이 PC/사용자 계정에서는 OBS 비밀번호를 읽을 수 없습니다 – 다시 입력하세요.',
    'Als neues Projekt speichern':
        '새 프로젝트로 저장',
    'Autosave aus':
        '자동 저장 꺼짐',
    'Bereich übernehmen':
        '범위 가져오기',
    'Bereich übernommen – Strg+Z stellt das Projekt wieder her.':
        '범위를 가져왔습니다 – Ctrl+Z로 프로젝트를 되돌릴 수 있습니다.',
    'Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. Deine Fassung liegt unter Sicherungen und lokal.':
        '프로젝트가 Fog Scout 밖에서 바뀌었거나 두 개 있습니다. 내 버전은 Sicherungen과 로컬에 보관됩니다.',
    'Die Aufnahme konnte nicht geprüft werden.':
        '녹화를 확인할 수 없습니다.',
    'Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz herunterladen.':
        '녹화가 클라우드에만 있습니다 – 확인하려면 전체를 다운로드해야 합니다.',
    'Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt ist anders). Es wurde nicht geladen.':
        '녹화가 저장된 프로젝트와 맞지 않습니다(내용이 다름). 불러오지 않았습니다.',
    'Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt.':
        '프로젝트의 클립을 읽을 수 없어 기본 클립을 표시합니다.',
    'Die Projektdatei ist unlesbar und wurde nicht geladen.':
        '프로젝트 파일을 읽을 수 없어 불러오지 않았습니다.',
    'Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist lokal gesichert.':
        '프로젝트 파일이 Fog Scout 밖에서 삭제되거나 이동되었습니다. 현재 상태는 로컬에 보관됩니다.',
    'Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.':
        '프로젝트 파일 이름이 바뀌었습니다. 현재 상태는 로컬에 보관됩니다.',
    'Dieses Projekt ist schon in einem anderen Fenster offen – hier wird nichts gespeichert.':
        '이 프로젝트는 이미 다른 창에서 열려 있습니다 – 여기서는 아무것도 저장되지 않습니다.',
    'Editor-Projekte automatisch speichern':
        '편집기 프로젝트 자동 저장',
    'Editor-Projekte nicht gesichert':
        '편집기 프로젝트가 보존되지 않음',
    'Editor-Projekte werden noch gesichert …':
        '편집기 프로젝트를 아직 보존하는 중 …',
    'Editor: automatisches Speichern an.':
        '편집기: 자동 저장 켜짐.',
    'Editor: automatisches Speichern aus – Strg+S speichert das Projekt.':
        '편집기: 자동 저장 꺼짐 – Ctrl+S로 프로젝트를 저장합니다.',
    'Eine wählen …':
        '하나를 선택하세요 …',
    'Erneut prüfen':
        '다시 확인',
    'Es gibt ein Projekt zu einer gleichnamigen, aber veränderten Aufnahme.':
        '같은 이름의 녹화에 대한 프로젝트가 있는데, 녹화가 바뀌었습니다.',
    "In diesem Bild ist kein Kasten zu sehen.": "이 화면에는 보이는 상자가 없습니다.",
    "Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt ihn.": "이 컷은 편집되었습니다(클립 {n}개). 미리 보기의 범위({a}–{b})를 가져오면 바뀝니다.",
    "Schnitt behalten": "컷 유지",
    'Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt seine Clips.':
        '이 녹화에는 저장된 프로젝트가 있습니다(클립 {n}개). 미리 보기의 범위({a}–{b})를 가져오면 프로젝트의 클립이 바뀝니다.',
    'Gespeichertes Projekt gefunden – die Aufnahme wird geprüft.':
        '저장된 프로젝트를 찾았습니다 – 녹화를 확인하는 중입니다.',
    'Kein Projekt':
        '프로젝트 없음',
    'Kein Projekt – Strg+S legt ein neues an.':
        '프로젝트 없음 – Ctrl+S로 새로 만듭니다.',
    'Keine öffnen':
        '아무것도 열지 않음',
    'Laden':
        '불러오기',
    'Lokal gesicherter Stand eines fehlenden Projekts gefunden.':
        '없어진 프로젝트의 로컬 보관 상태를 찾았습니다.',
    'Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen gehen dann verloren.':
        '편집기 상태 중 하나 이상이 프로젝트에도 로컬에도 보관되지 않았습니다(저장이 멈췄거나 폴더에 접근할 수 없음). 그래도 종료할까요? 보존되지 않은 변경 사항은 사라집니다.',
    'Neu beginnen':
        '새로 시작',
    'Neuerer Stand aus der lokalen Rettungskopie geladen.':
        '로컬 복구 사본에서 더 새로운 상태를 불러왔습니다.',
    'Neues Projekt':
        '새 프로젝트',
    'Nicht laden':
        '불러오지 않음',
    'Nicht schliessen':
        '닫지 않음',
    'Nicht wiederherstellen':
        '복원하지 않음',
    'Nichts tun':
        '아무것도 하지 않음',
    'Ohne Prüfung laden':
        '확인 없이 불러오기',
    'Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, gleiche Grösse).':
        'Fog Scout 1.17 이하의 프로젝트를 찾았습니다(같은 이름, 같은 크기).',
    'Projekt aus neuerer Version – wird nicht überschrieben':
        '더 새로운 버전의 프로젝트 – 덮어쓰지 않음',
    'Projekt behalten':
        '프로젝트 유지',
    'Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen.':
        '프로젝트를 열었습니다 – 미리 보기의 범위는 가져오지 않았습니다.',
    'Projekt nicht gespeichert und keine Rettungskopie möglich: {why}':
        '프로젝트가 저장되지 않았고 복구 사본도 만들 수 없습니다: {why}',
    'Projekt wiederherstellen':
        '프로젝트 복원',
    'Projekt wird gespeichert …':
        '프로젝트를 저장하는 중 …',
    'Projekt wird gesucht …':
        '프로젝트를 찾는 중 …',
    'Prüfen':
        '확인',
    'Prüft Aufnahme …':
        '녹화를 확인하는 중 …',
    'Prüft Aufnahme … {p} %':
        '녹화를 확인하는 중 … {p}%',
    'Speichern und schliessen':
        '저장하고 닫기',
    'Trotzdem laden':
        '그래도 불러오기',
    'Trotzdem schliessen':
        '그래도 닫기',
    'Ungespeicherte Änderungen von {when} gefunden.':
        '{when}의 저장되지 않은 변경 사항을 찾았습니다.',
    'Ungespeicherte Änderungen.':
        '저장되지 않은 변경 사항.',
    'Update wartet: Editor-Projekte werden gesichert …':
        '업데이트 대기 중: 편집기 프로젝트를 보존하는 중 …',
    'Verwerfen und schliessen':
        '버리고 닫기',
    'Wiederherstellen':
        '복원',
    'Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die ganze Aufnahme ist, kann Fog Scout nicht bestätigen.':
        '이 녹화에는 완전히 확인된 적 없는 프로젝트가 있습니다. 시작, 끝, 크기는 맞지만 녹화 전체인지는 Fog Scout가 확인할 수 없습니다.',
    'Zuordnung nicht geprüft':
        '연결이 확인되지 않음',
    '{n} Projektdateien passen zu dieser Aufnahme – keine wurde geöffnet.':
        '이 녹화와 맞는 프로젝트 파일이 {n}개 있습니다 – 아무것도 열지 않았습니다.',
    '● Änderungen':
        '● 변경 사항',
    '⚠ Mehrere Projektdateien – Auswahl nötig':
        '⚠ 프로젝트 파일 여러 개 – 하나를 선택하세요',
    '⚠ Nicht gespeichert – {why}':
        '⚠ 저장되지 않음 – {why}',
    '⚠ Nicht im Projekt gespeichert – lokal gesichert':
        '⚠ 프로젝트에 저장되지 않음 – 로컬에 보관됨',
    '⚠ Projekt ausserhalb geändert':
        '⚠ 프로젝트가 외부에서 바뀜',
    '⚠ Projektdatei fehlt – Änderungen nur lokal gesichert':
        '⚠ 프로젝트 파일 없음 – 변경 사항은 로컬에만 보관됨',
    '⚠ Speichern hängt':
        '⚠ 저장이 멈춤',
    '✓ Gespeichert {at}':
        '✓ {at}에 저장됨',
    'Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S schreibt das Projekt; dazwischen hält der Editor einen lokalen Wiederherstellungsstand.':
        '큰 편집기는 프로젝트를 자동으로 저장합니다(변경 후 1.5초, 끄는 동안에는 저장하지 않음) – 백업과 함께, 프로젝트 파일을 쓸 수 없을 때를 대비한 로컬 사본도 만듭니다. 끄기: Ctrl+S로만 프로젝트를 씁니다. 그사이 편집기는 로컬 복구 상태를 유지합니다.',
    'Auf alle Clips':
        '모든 클립에',
    'Bild bei {at} der Aufnahme · {length} s ohne Ton':
        '녹화의 {at} 화면 · 소리 없이 {length}초',
    'Den Ausschnitt am Anfang des Clips in der Vorschau ziehen – dazwischen fährt die Kamera gleichmässig.':
        '미리 보기에서 클립 시작 지점의 프레임을 끄세요 – 그 사이에는 카메라가 고르게 움직입니다.',
    'Den Ausschnitt am Ende des Clips in der Vorschau ziehen.':
        '미리 보기에서 클립 끝 지점의 프레임을 끄세요.',
    'Der Clip zeigt wieder das ganze Bild.':
        '클립이 다시 화면 전체를 표시합니다.',
    'Effekte entfernen':
        '효과 제거',
    'Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start.':
        '고정 프레임: 시작과 끝이 같음 – 끝 프레임이 시작을 따릅니다.',
    'End-Ausschnitt':
        '끝 프레임',
    'Farbe auf alle {n} Clips übernommen.':
        '색상을 클립 {n}개 모두에 적용했습니다.',
    'Heller oder dunkler – nur dieser Clip.':
        '더 밝게 또는 어둡게 – 이 클립만.',
    'Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen.':
        '이 클립의 밝기, 대비, 채도를 녹화된 그대로 되돌립니다.',
    'Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton.':
        '재생 헤드 위치의 화면을 설정한 시간 동안 멈춰 보여 줍니다(P 키) – 소리 없이.',
    'Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.':
        '더 진하거나 연한 색상, 맨 왼쪽은 흑백 – 이 클립만.',
    'Mehr oder weniger Kontrast – nur dieser Clip.':
        '대비를 높이거나 낮춥니다 – 이 클립만.',
    'Ohne Bewegung':
        '움직임 없음',
    'Rückwärts':
        '역재생',
    'Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.':
        '역재생은 클립당 최대 {n}초까지 가능합니다 – 먼저 이 클립을 분할하세요.',
    'Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens {n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).':
        '클립을 소리까지 거꾸로 재생합니다. 이 녹화에서는 클립당 최대 {n}초(그 이상은 ffmpeg가 메모리를 너무 많이 씀).',
    'Standbild am Abspielkopf einfügen':
        '재생 헤드에 정지 화면 삽입',
    'Standbild einfügen':
        '정지 화면 삽입',
    'Standbild eingefügt: {n} s ohne Ton.':
        '정지 화면 삽입됨: 소리 없이 {n}초.',
    'Standbild hier einfügen':
        '여기에 정지 화면 삽입',
    'Standbild – Clip {n} von {total}':
        '정지 화면 – 클립 {n}/{total}',
    'Start-Ausschnitt':
        '시작 프레임',
    'Wie lange ein Standbild steht – für ein neues, oder für das markierte Standbild.':
        '정지 화면이 유지되는 시간 – 새 정지 화면 또는 선택한 정지 화면에 적용.',
    'Zoom':
        '확대',
    'Zoom entfernen':
        '확대 제거',
    'Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – Esc beendet.':
        '확대: 미리 보기에서 프레임을 끌거나 모서리를 당겨 크기를 바꾸세요 – Esc로 종료.',
    '{n}  Standbild {length} s':
        '{n}  정지 화면 {length}초',
    'Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig).':
        '이 클립의 밝기, 대비, 채도를 타임라인의 모든 클립에 적용합니다(한 단계, Ctrl+Z로 되돌림).',
    'Als Short anzeigen':
        '쇼츠로 보기',
    'Beginnt hier':
        '여기서 시작',
    'Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.':
        '텍스트가 재생 헤드부터 {n}초 동안 쇼츠 아래쪽에 표시됩니다.',
    'Der markierte Untertitel beginnt am Abspielkopf.':
        '선택한 자막이 재생 헤드에서 시작합니다.',
    'Der markierte Untertitel endet am Abspielkopf.':
        '선택한 자막이 재생 헤드에서 끝납니다.',
    'Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen.':
        '미리 보기는 제목과 자막이 들어간 완성된 세로 동영상을 보여 줍니다 – 그림과 가리기는 내보내기에 들어가며 여기에는 표시되지 않습니다.',
    'Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen.':
        '이 편집은 파트, 그림 또는 자막이 너무 많아 한 번에 내보낼 수 없습니다 – 두 번으로 나누어 내보내세요.',
    'Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.':
        '쇼츠는 최대 {limit}분인데 이 편집은 {seconds}초입니다 – 더 짧게 자르세요.',
    'Endet hier':
        '여기서 끝',
    'Entfernen':
        '제거',
    'Entfernt den markierten Untertitel.':
        '선택한 자막을 제거합니다.',
    'Erst den Text des Untertitels eingeben.':
        '먼저 자막 텍스트를 입력하세요.',
    'Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min':
        'YouTube Shorts와 TikTok용 세로 1080×1920, 최대 3분',
    'Schriftgrösse des Titels.':
        '제목의 글꼴 크기.',
    'Short / TikTok (9:16)':
        '쇼츠 / TikTok(9:16)',
    'Short 1080×1920, {fps} fps':
        '쇼츠 1080×1920, {fps}fps',
    'Text eingeben, dann „Untertitel am Abspielkopf“':
        '텍스트를 입력한 다음 ‘재생 헤드에 자막’',
    'Titel':
        '제목',
    'Titel oben (leer = keiner)':
        '위쪽 제목(비워 두면 없음)',
    'Unscharfer Hintergrund':
        '흐린 배경',
    'Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der 9:16-Ausschnitt unter Bild) füllt das Hochformat.':
        '흐린 배경: 가운데에 게임 화면 전체, 위아래에 같은 화면을 흐리게. 자르기: 가운데(또는 이미지의 9:16 자르기)가 세로 화면을 채웁니다.',
    'Untertitel':
        '자막',
    'Untertitel am Abspielkopf':
        '재생 헤드에 자막',
    'Zuschnitt 9:16':
        '9:16 자르기',
    'gross':
        '크게',
    'klein':
        '작게',
    'mittel':
        '보통',
    '⚠ länger als {n} min – so nicht exportierbar':
        '⚠ {n}분보다 김 – 이대로는 내보낼 수 없습니다',
    '(Datei fehlt – wird nicht exportiert)':
        '(파일 없음 – 내보내지 않음)',
    'Beginnt am Abspielkopf':
        '재생 헤드에서 시작',
    'Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt ihn am meisten. Aus: beide gleich laut wie eingestellt.':
        '음악이 재생되는 동안 게임 소리가 자동으로 작아집니다 – ‘강하게’가 가장 많이 줄입니다. 끄기: 둘 다 설정한 음량 그대로.',
    'Der markierte Ton-Clip beginnt am Abspielkopf.':
        '선택한 오디오 클립이 재생 헤드에서 시작합니다.',
    'Die Musik wird am Anfang des Clips lauter.':
        '클립 시작 부분에서 음악이 페이드 인됩니다.',
    'Die Musik wird zum Ende des Clips leiser.':
        '클립 끝으로 갈수록 음악이 페이드 아웃됩니다.',
    'Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im Export läuft die Musik weiter.':
        '미리 보기에서도 음악이 재생됩니다 – 정지 화면은 미리 보기에서는 무음이지만 내보내기에서는 음악이 계속 재생됩니다.',
    'Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die Spur A2 legen – oder die Datei direkt auf A2 ziehen.':
        '직접 준비한 오디오 또는 동영상 파일(음악, 해설)을 재생 헤드 위치의 A2 트랙에 넣습니다 – 또는 파일을 A2로 끌어 놓으세요.',
    'Höchstens {n} Ton-Clips.':
        '오디오 클립은 최대 {n}개.',
    'Kein Ton in {file}.':
        '{file}에 소리가 없습니다.',
    'Keine Ton- oder Videodatei: {file}':
        '오디오 또는 동영상 파일이 아닙니다: {file}',
    'Lautstärke':
        '음량',
    'Lautstärke der ganzen Spur A2.':
        'A2 트랙 전체의 음량.',
    'Lautstärke des Spieltons im fertigen Clip.':
        '완성된 클립에서 게임 소리의 음량.',
    'Lautstärke nur dieses Ton-Clips.':
        '이 오디오 클립만의 음량.',
    'Lese {file} …':
        '{file} 읽는 중 …',
    'Musik aus':
        '음악 아웃',
    'Musik ein':
        '음악 인',
    'Musik hinzufügen':
        '음악 추가',
    'Musik hinzufügen …':
        '음악 추가 …',
    'Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“':
        '음악이나 해설을 여기로 끌어 놓으세요 – 또는 오른쪽 클릭 ‘음악 추가 …’',
    'Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt.':
        '선택한 오디오 클립을 A2 트랙에서 뺍니다 – 파일은 유지됩니다.',
    'Noch keine Musik – Spielton wie aufgenommen.':
        '아직 음악 없음 – 게임 소리는 녹음된 그대로.',
    'Spielton':
        '게임 소리',
    'Spielton unter Musik':
        '음악 아래 게임 소리',
    'Ton und Video':
        '오디오 및 동영상',
    'Ton-Clip entfernen':
        '오디오 클립 제거',
    'Ton-Clip {file} entfernt – die Datei bleibt.':
        '오디오 클립 {file} 제거됨 – 파일은 유지됩니다.',
    'leicht':
        '약하게',
    'stark':
        '강하게',
    '{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.':
        '{file}이(가) {at}부터 A2에 있습니다 – 그 아래에서 게임 소리가 작아집니다.',
    '{file}: {start} – {end} der Datei, im Clip ab {at}':
        '{file}: 파일의 {start} – {end}, 클립에서는 {at}부터',
    '{n} Ton-Clip(s) auf A2.':
        'A2에 오디오 클립 {n}개.',
    'Als Montage öffnen …':
        '몽타주로 열기 …',
    "Anderes Bildformat: Die Zensur-Kästen verdecken hier je zwei Stellen, die der ersten Aufnahme und die umgerechnete – bitte prüfen.":
        "화면 비율이 다릅니다. 각 가리기 상자가 여기서 첫 녹화의 위치와 환산된 위치, 두 곳을 가립니다 – 확인하세요.",
    'Andere Grösse ({w}×{h}) – im Export mit schwarzen Rändern eingepasst.':
        '크기가 다릅니다({w}×{h}) – 내보낼 때 검은 테두리로 맞춥니다.',
    'Aufnahme fehlt oder ist nicht lesbar: {file}':
        '녹화가 없거나 읽을 수 없습니다: {file}',
    'Eine Montage übernimmt keinen Bereich aus der Vorschau.':
        '몽타주는 미리 보기의 범위를 가져오지 않습니다.',
    'Erst wenn das Projekt geladen ist.':
        '프로젝트를 불러온 후에만 가능합니다.',
    'Für eine Montage mindestens zwei Videos markieren.':
        '몽타주를 만들려면 동영상을 두 개 이상 선택하세요.',
    'Höchstens {n} Aufnahmen in einer Montage.':
        '몽타주에는 녹화를 최대 {n}개까지 넣을 수 있습니다.',
    'Jetzt eine Montage – sie wird unter Clips → Montagen gespeichert. Das Projekt der Runde bleibt, wie es zuletzt gespeichert war.':
        '이제 몽타주입니다 – 클립 → Montagen에 저장됩니다. 라운드의 프로젝트는 마지막으로 저장한 그대로 유지됩니다.',
    'Montage aus {n} Aufnahmen':
        '녹화 {n}개의 몽타주',
    'Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}':
        '몽타주를 열 수 없습니다 – 첫 번째 녹화가 없습니다: {file}',
    'Montage {date}':
        '몽타주 {date}',
    'Nicht gefunden: {files} – ihre Clips sind rot, Exportieren geht erst, wenn sie entfernt sind.':
        '찾을 수 없음: {files} – 해당 클립은 빨간색으로 표시되며, 제거하면 내보낼 수 있습니다.',
    'Nur lesen':
        '읽기 전용',
    'Trotzdem verwenden':
        '그래도 사용',
    'Video nicht lesbar: {file}':
        '동영상을 읽을 수 없습니다: {file}',
    '{file} ist nicht mehr dieselbe Aufnahme wie beim Speichern.':
        '{file}은(는) 저장할 때와 같은 녹화가 아닙니다.',
    '{file}: {n} Clip(s) angehängt.':
        '{file}: 클립 {n}개 추가됨.',
    'Audiomediathek':
        '오디오 보관함',
    'Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt Ton, sobald du zurück im Editor bist.':
        '브라우저에서 오디오 보관함을 열었습니다 – 다운로드한 트랙은 편집기로 돌아오면 소리 섹션에 나타납니다.',
    'Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:':
        '다운로드 폴더에 새로 있음 – 클릭하면 재생 헤드 위치의 A2에 넣습니다:',
    'Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene MP3s erscheinen hier darunter.':
        '브라우저에서 YouTube 오디오 보관함을 엽니다: 동영상에 써도 되는 무료 음악과 효과음(Content ID 소유권 주장 없음). 다운로드한 MP3는 아래에 나타납니다.',
    'Status, aktuelle Map und deine Runden auf einen Blick':
        '상태, 현재 맵, 내 라운드를 한눈에',
    'Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen':
        '모든 콜아웃 맵 – 보기, 직접 표시, 내 이미지와 메모',
    'Was im Spiel erscheint, wo und wie gross':
        '게임에 무엇을, 어디에, 얼마나 크게 표시할지',
    'Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert':
        '내 라운드, 처치, 대기 시간 – 이 PC에만 저장',
    'Runden, Clips und Screenshots – abspielen, schneiden, aufräumen':
        '라운드, 클립, 스크린샷 – 재생, 자르기, 정리',
    'Alles, was Fog Scout tut – suchen mit Strg+F':
        'Fog Scout가 하는 모든 것 – Ctrl+F로 검색',
    'Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche':
        '프로그램이 한 일 – 확인 및 문제 해결용',
    'Übersicht öffnen':
        '개요 열기',
    'Funktionen':
        '기능',
    'aktiv':
        '활성',
    'wartet auf DBD':
        'DBD를 기다리는 중',
    'nimmt auf':
        '녹화 중',
    'verbunden':
        '연결됨',
    'verbindet …':
        '연결하는 중 …',
    'Fehler – Details im Log':
        '오류 – 자세한 내용은 로그에',
    'nur unter Windows':
        'Windows 전용',
    'HWiNFO fehlt':
        'HWiNFO 없음',
    'Mediensteuerung nicht verfügbar':
        '미디어 컨트롤을 사용할 수 없음',
    'Anmeldung nötig':
        '로그인 필요',
    'keine Client-ID':
        '클라이언트 ID 없음',
    'Suche leeren':
        '검색 지우기',
    'Runden · BP/h erst mit Match-Daten':
        '라운드 · BP/시는 매치 데이터가 필요합니다',
    'Verbindung prüfen …':
        '연결 확인 …',
    '{n} Marken':
        '표시 {n}개',
    '1 Marke':
        '표시 1개',
    'Keine Aufnahme passt zu den Filtern oben.':
        '위 필터와 일치하는 녹화가 없습니다.',
    'Kein Clip passt zu den Filtern oben.':
        '위 필터와 일치하는 클립이 없습니다.',
    'Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus.':
        '표시할 줄 없음 – 로그가 비어 있거나 검색과 카테고리가 모두 숨기고 있습니다.',
    'OBS nicht verbunden':
        'OBS 연결 안 됨',
    'Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt sie.':
        '여기서 처치, 탈출, 블러드포인트는 사용자 지정 게임을 빼고 집계됩니다 – 역할 ‘사용자 지정 게임’에서 볼 수 있습니다.',
    'Keine Runden in dieser Auswahl – „Filter zurücksetzen“ zeigt wieder alle.':
        '이 선택에는 라운드가 없습니다 – ‘필터 초기화’를 누르면 모두 다시 표시됩니다.',
    'In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, Entkommen und Bloodpoints.':
        '이 선택의 어떤 라운드도 통계 페이지의 매치와 연결되어 있지 않습니다 – 그래서 처치, 탈출, 블러드포인트가 없습니다.',
    'Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        '처치, 탈출, 블러드포인트는 통계 페이지에서 가져옵니다 – 이를 위해 매치 데이터를 한 번 설정하세요.',
    'Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende erkannt wurde). Zuletzt: {map}, {when}.':
        '집계되지 않음: 라운드 종료 인식 실패 {n}회(종료를 인식하기 전에 다음 맵이 나옴). 마지막: {map}, {when}.',
    '{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und eingetragenen Farming-Gegnern erkannt.':
        'Fog Scout 없이 플레이한 {n}개를 매치 데이터에서 집계했습니다. ‘오늘’에는 포함되지 않습니다. 여기서 파밍은 같은 상대와의 짧은 연속 라운드, 가득 찬 점수, 등록한 파밍 파트너로 구분합니다.',
    '{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '라운드 종료를 {n}회 인식하지 못했지만 통계 페이지의 길이로 집계했습니다.',
    '{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – nicht gezählt. Zuletzt: {map}, {when}.':
        '매치 도중 맵을 잘못 읽음 {n}회(통계 페이지에 이미 진행 중인 매치가 있었음) – 집계되지 않음. 마지막: {map}, {when}.',
    'Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller Spielsprachen und in Abkürzungen.':
        '‘{text}’와(과) 일치하는 맵이 없습니다. 검색은 모든 게임 언어의 맵 및 렐름 이름과 약어를 찾습니다.',
    'Leert das Suchfeld und zeigt wieder alle Maps.':
        '검색 필드를 지우고 모든 맵을 다시 표시합니다.',
    '{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n1. „API-Key holen“ und den Key hier einfügen.\n2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n3. Anhaken, wo {ki} helfen darf.':
        '{ki}는 클릭할 때만 돕고 제안만 합니다. 확인하기 전에는 아무것도 실행되지 않습니다.\n1. ‘API 키 받기’로 키를 받아 여기에 붙여 넣습니다.\n2. ‘크레딧 추가’ – {ki} 구독은 여기에 적용되지 않습니다.\n3. {ki}가 도와도 되는 곳에 체크합니다.',
    'Zeigt in der Musikkarte, was in Spotify als Nächstes kommt. Gelesen wird nur die Warteschlange.\n1. Im Developer-Dashboard „Create app“ anlegen (API „Web API“), als Redirect URI genau {uri}\n2. Die Client-ID hier einfügen.\n3. „Mit Spotify verbinden“.':
        'Spotify에서 다음에 나올 곡을 음악 카드에 표시합니다. 대기열만 읽습니다.\n1. 개발자 대시보드에서 ‘Create app’(API ‘Web API’)을 만들고 Redirect URI에 정확히 {uri} 입력\n2. Client ID를 여기에 붙여 넣습니다.\n3. ‘Spotify에 연결’을 누릅니다.',
    'Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, höchstens 100 am Tag.\n1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\nFür Playlists einmal neu verbinden.':
        '클립은 자동으로, 라운드는 요청할 때만 업로드합니다. 로비나 라운드 중에는 하지 않으며 하루 최대 100개입니다.\n1. Google Cloud Console에서 프로젝트를 만들고 ‘YouTube Data API v3’를 사용 설정합니다.\n2. OAuth 클라이언트 ‘데스크톱 앱’을 만들고 동의 화면을 게시합니다.\n3. 여기서 JSON 파일을 불러온 뒤 ‘YouTube에 연결’을 누릅니다.\n재생목록을 쓰려면 한 번 더 연결하세요.',
    'Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).':
        'OAuth 클라이언트를 만든 후 Google이 다운로드로 제공하는 ‘client_secret_….json’ 파일(‘JSON 다운로드’)에서 클라이언트 ID와 클라이언트 보안 비밀을 읽습니다. 파일은 읽기만 하고 그대로 둡니다. 보안 비밀은 Windows 암호화로 설정에 저장됩니다(그렇지 않으면 종료할 때까지만 유지).',
    'Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.':
        '브라우저에서 Google 로그인을 엽니다(‘동영상 업로드’ 권한만). 그 후 브라우저가 127.0.0.1로 돌아오고, 프로그램은 동의를 이 PC에 Windows 암호화로 보관합니다(그렇지 않으면 종료할 때까지만). 이를 위해 로그인 중에만 빈 포트에서 한 번 수신합니다.',
    'Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.':
        '브라우저에서 Spotify 로그인을 엽니다. 동의하면 브라우저가 127.0.0.1로 돌아오고 프로그램이 동의를 보관합니다(Windows 암호화로 이 PC에만 – 그렇지 않으면 종료할 때까지만). 이를 위해 로그인 중에만 이 포트에서 한 번 수신합니다.',
    '({how})':
        '({how})',
    '{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird er nicht gespeichert.':
        '{ki}: API 키는 종료할 때까지만 유지됩니다 – Windows 암호화를 사용할 수 없어 저장되지 않습니다.',
    '{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu eintragen oder „Key löschen“.':
        '{ki}: 저장된 키를 이 PC에서 읽을 수 없습니다 – 다시 입력하거나 ‘키 삭제’를 사용하세요.',
    'OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'OBS 비밀번호는 종료할 때까지만 유지됩니다 – Windows 암호화를 사용할 수 없어 저장되지 않습니다.',
    'OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist nicht verfügbar.':
        'OBS 비밀번호가 암호화되지 않은 채 저장되어 있습니다 – Windows 암호화를 사용할 수 없습니다.',
    'Spotify: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'Spotify: 연결됨 – 종료할 때까지만, Windows 암호화를 사용할 수 없습니다.',
    'Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): {names}.':
        '암호화되지 않은 채 저장됨(이전 것, Windows 암호화를 사용할 수 없음): {names}.',
    'YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'YouTube: 클라이언트 보안 비밀은 종료할 때까지만 유지됩니다 – Windows 암호화를 사용할 수 없어 저장되지 않습니다.',
    'YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'YouTube: 연결됨 – 종료할 때까지만, Windows 암호화를 사용할 수 없습니다.',
    'nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar':
        '이 세션에서만 – Windows 암호화를 사용할 수 없습니다',
    'unverschlüsselt gespeichert (alt)':
        '암호화되지 않은 채 저장됨(이전)',
    'verschlüsselt gespeichert':
        '암호화되어 저장됨',
    'Befehlspalette':
        '명령 팔레트',
    'Suchen':
        '검색',
    'Vorschläge':
        '제안',
    'OBS-Verbindung':
        'OBS 연결',
    'Port und Passwort von OBS stehen unter Verbindungen → OBS.':
        'OBS 포트와 비밀번호는 연결 → OBS에 있습니다.',
    'Qualität: {word} – {mbps} Mbit/s bei {size}':
        '품질: {word} – {size}에서 {mbps}Mbit/s',
    'Qualität: Einstellungen prüfen':
        '품질: 설정을 확인하세요',
    'Qualität: gemessen wird während einer Aufnahme':
        '품질: 녹화 중 측정됨',
    '{words} (letzte Aufnahme)':
        '{words}(마지막 녹화)',
    'gut':
        '좋음',
    'knapp':
        '경계선',
    'matschig':
        '뭉개짐',
    'Einstellungen prüfen':
        '설정을 확인하세요',
    'Qualität verbessern …':
        '품질 개선 …',
    'OBS-Werte zurücksetzen':
        'OBS 값 복원',
    'Aufnahmequalität':
        '녹화 품질',
    'In OBS einstellen':
        'OBS에 설정',
    'Empfohlen (in OBS einzustellen):':
        '권장(OBS에 설정):',
    'Diese Werte lassen sich nur in OBS selbst einstellen – Fog Scout zeigt, wo.':
        '이 값은 OBS 자체에서만 설정할 수 있습니다 – Fog Scout가 위치를 알려 줍니다.',
    'Einstellen geht erst nach der Aufnahme.':
        '설정은 녹화가 끝난 후에만 바꿀 수 있습니다.',
    'Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):':
        'Fog Scout가 OBS에 설정하는 값(이전 값은 보관됨):',
    'Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?':
        '‘OBS에 설정’ 이전의 OBS 값을 복원할까요?',
    'Nichts einzustellen.':
        '설정할 것이 없습니다.',
    'OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen.':
        'OBS가 녹화 중입니다 – 녹화가 끝난 후 품질을 바꾸세요.',
    'In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten.':
        'OBS에 설정됨 – 모든 값이 확실히 적용되도록 OBS를 한 번 다시 시작하세요.',
    'OBS-Einstellungen zurückgesetzt.':
        'OBS 설정이 복원되었습니다.',
    'OBS nimmt mit der Qualität „wie Stream“ bzw. „klein“ auf – „Kaum unterscheidbare Qualität“ ist viel schärfer.':
        'OBS가 ‘방송과 같음’ 또는 ‘작음’ 품질로 녹화합니다 – ‘구별할 수 없는 품질’이 훨씬 선명합니다.',
    'OBS skaliert das Bild herunter ({base} → {out}) – das macht es weich.':
        'OBS가 화면을 축소합니다({base} → {out}) – 그래서 흐려집니다.',
    'OBS nimmt mit {fps} Bildern pro Sekunde auf – 60 wirken in Bewegung viel klarer.':
        'OBS가 초당 {fps}프레임으로 녹화합니다 – 60이면 움직임이 훨씬 선명합니다.',
    'Der CPU-Encoder kommt nicht mit (übersprungene Bilder) – den Encoder der Grafikkarte nehmen.':
        'CPU 인코더가 따라가지 못합니다(프레임 건너뜀) – 그래픽 카드의 인코더를 사용하세요.',
    'Die Bitrate ist für dieses Bild zu niedrig – die Ratensteuerung des Encoders auf CQP 18 stellen (siehe Anleitung).':
        '이 화면에 비해 비트레이트가 너무 낮습니다 – 인코더의 속도 제어를 CQP 18로 설정하세요(단계 참조).',
    'Die Bitrate reicht knapp – mit CQP 18 bleibt das Bild auch in schnellen Szenen scharf.':
        '비트레이트가 겨우 충분합니다 – CQP 18이면 빠른 장면에서도 화면이 선명하게 유지됩니다.',
    'Ausgabeauflösung = Basisauflösung ({size})':
        '출력 해상도 = 기본 해상도({size})',
    'Bildrate 60':
        '프레임 레이트 60',
    'Aufnahmequalität „Kaum unterscheidbare Qualität“':
        '녹화 품질 ‘구별할 수 없는 품질’',
    'Aufnahme nicht mehr herunterskalieren':
        '녹화 크기 조정 중지',
    'OBS → Einstellungen → Ausgabe (Modus „Einfach“) → Aufnahme:':
        'OBS → 설정 → 출력(방식 ‘단순’) → 녹화:',
    'Aufnahmequalität: „Kaum unterscheidbare Qualität, große Dateigröße“':
        '녹화 품질: ‘구별할 수 없는 품질, 큰 파일 크기’',
    'Encoder: Hardware (NVENC/AMD/QSV), wenn vorhanden':
        '인코더: 가능하면 하드웨어(NVENC/AMD/QSV)',
    'Aufnahmeformat: MKV oder Hybrid-MP4':
        '녹화 형식: MKV 또는 하이브리드 MP4',
    'Video: Ausgabeauflösung = Basisauflösung, Bildrate 60':
        '비디오: 출력 해상도 = 기본 해상도, 프레임 레이트 60',
    'OBS → Einstellungen → Ausgabe (Modus „Erweitert“) → Reiter „Aufnahme“:':
        'OBS → 설정 → 출력(방식 ‘고급’) → ‘녹화’ 탭:',
    'Video-Encoder: NVIDIA NVENC H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '비디오 인코더: NVIDIA NVENC H.264 또는 HEVC(‘방송 인코더 사용’ 아님)',
    'Ausgabe neu skalieren: aus':
        '출력 크기 조정: 끄기',
    'x264: Frequenzsteuerung CRF, Wert 18, Voreinstellung veryfast':
        'x264: 속도 제어 CRF, 값 18, 프리셋 veryfast',
    'Frequenzsteuerung: CQP, CQ-Level 18 (HEVC 20)':
        '속도 제어: CQP, CQ 수준 18(HEVC 20)',
    'Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf: zwei Durchläufe (Viertelauflösung)':
        '프리셋: P5: Slow(좋은 품질), 튜닝: 고품질, 멀티패스: 2패스(1/4 해상도)',
    'Profil: high (HEVC: main), Keyframe-Intervall: 2 s':
        '프로필: high(HEVC: main), 키프레임 간격: 2초',
    'Danach eine kurze Runde aufnehmen – die Karte zeigt die neue Bitrate.':
        '그다음 짧은 라운드를 녹화하세요 – 카드에 새 비트레이트가 표시됩니다.',
    'Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt „In OBS einstellen“ ein, die alten Werte werden gemerkt.':
        '녹화가 흐려지는 원인과 OBS를 가장 잘 설정하는 방법 – 요청으로 설정할 수 있는 것(출력 해상도, 프레임 레이트, 단순 녹화 품질)은 ‘OBS에 설정’이 설정하며, 이전 값은 보관됩니다.',
    'Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.':
        '‘OBS에 설정’ 이전의 OBS 값을 복원합니다.',
    'Clips und Editor':
        '클립 및 편집기',
    'Sicherung und Ordner':
        '백업 및 폴더',
    'Wann aufgenommen wird':
        '녹화 시점',
    'Video-Encoder: AMD HW H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '비디오 인코더: AMD HW H.264 또는 HEVC(‘방송 인코더 사용’ 아님)',
    'Frequenzsteuerung: CQP, QP-Werte 18 (HEVC 20)':
        '속도 제어: CQP, QP 값 18(HEVC 20)',
    'Voreinstellung: Qualität':
        '프리셋: 품질',
    'Video-Encoder: QuickSync H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        '비디오 인코더: QuickSync H.264 또는 HEVC(‘방송 인코더 사용’ 아님)',
    'Frequenzsteuerung: ICQ (oder CQP), Wert 18':
        '속도 제어: ICQ(또는 CQP), 값 18',
    'Target Usage: TU1 bis TU4 – kleiner = bessere Qualität':
        'Target usage: TU1–TU4 – 낮을수록 품질이 좋음',
    'Video-Encoder: der Grafikkarten-Encoder (NVENC, AMF oder QuickSync), wenn OBS einen anbietet – sonst x264':
        '비디오 인코더: OBS가 제공하면 그래픽 카드의 인코더(NVENC, AMF 또는 QuickSync) – 아니면 x264',
    'Video-Encoder: einen eigenen wählen (nicht „Stream-Encoder verwenden“), am besten den der Grafikkarte, wenn OBS einen anbietet':
        '비디오 인코더: 별도 인코더 선택(‘방송 인코더 사용’ 아님), OBS가 제공하면 그래픽 카드의 것이 가장 좋음',
    'Frequenzsteuerung: gleichbleibende Qualität (CQP, CQ, ICQ oder CRF) um 18 statt einer festen niedrigen Bitrate':
        '속도 제어: 낮은 고정 비트레이트 대신 18 정도의 일정 품질(CQP, CQ, ICQ 또는 CRF)',
    'Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.':
        '비트레이트, 해상도, 프레임 레이트, 코덱으로 추정한 값입니다 – 화면 내용, 움직임, 인코더 프리셋, 소스에 따라 결과가 달라집니다.',
    'Start und Meldungen':
        '시작 및 알림',
    'Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.':
        'Fog Scout는 Windows와 함께 시작해 DBD가 실행될 때까지 알림 영역(시계 옆)에서 조용히 기다릴 수 있습니다. 로비 알림은 매치를 찾으면 소리로 알려 줍니다.',
    'Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.':
        '설정, 라운드, 로그, 백업이 있는 폴더를 탐색기에서 엽니다.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Bilder im Bild-Editor an {ki} schicken“ einschalten und einen API-Key eintragen.':
        '꺼짐 – 설정 → 연결 → {ki}에서 ‘이미지 편집기의 이미지를 {ki}에게 보내기’를 켜고 API 키를 입력하세요.',
    'Ausschnitt ausserhalb des Bildes':
        '이미지 밖의 자르기',
    'Bereich unkenntlich machen ({x} %, {y} %)':
        '영역 가리기({x}%, {y}%)',
    'Bilder im Bild-Editor an {ki} schicken':
        '이미지 편집기의 이미지를 {ki}에게 보내기',
    'Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        '이미지에 플레이어 이름이 보일 수 있습니다 – ‘제안’을 클릭할 때만, 축소된 채 메모리에서만 {ki}에게 갑니다. 이미 가린 영역은 가려진 채로 유지됩니다. 통계 질문은 역할, 살인마, 맵, 지역, 시간대별 개수와 비율만 보냅니다 – 개별 라운드나 플레이어 이름은 보내지 않습니다.',
    '{ki} hat keine Antwort gegeben.':
        '{ki}가 답변하지 않았습니다.',
    '{ki} zur Statistik fragen: „{q}“':
        '통계에 대해 {ki}에게 묻기: ‘{q}’',
    '{ki}: Key eingetragen, {ki} ist überall aus.':
        '{ki}: 키가 입력되었지만 {ki}는 모든 곳에서 꺼져 있습니다.',
    'Das Bild hat sich inzwischen geändert – bitte neu vorschlagen.':
        '그사이에 이미지가 바뀌었습니다 – 다시 제안을 요청하세요.',
    'Das Bild kann Spielernamen zeigen – es geht nur auf Klick an {ki} ({ki_host}), verkleinert und nur im Speicher.':
        '이미지에 플레이어 이름이 보일 수 있습니다 – 클릭할 때만, 축소된 채 메모리에서만 {ki}({ki_host})에게 갑니다.',
    'Das Bild lässt sich nicht für {ki} verkleinern.':
        '{ki}용으로 이미지를 축소할 수 없습니다.',
    'Das Standbild liess sich nicht lesen – nichts gesendet.':
        '정지 화면을 읽을 수 없습니다 – 아무것도 보내지 않았습니다.',
    'Die Statistik liess sich nicht zusammenfassen – Details im Log.':
        '통계를 요약할 수 없습니다 – 자세한 내용은 로그에 있습니다.',
    'Drehung ohne Winkel':
        '각도 없는 회전',
    'Farbe ohne Werte':
        '값 없는 색상',
    'Farbe: Helligkeit {b} %, Kontrast {c} %, Sättigung {s} %':
        '색상: 밝기 {b}%, 대비 {c}%, 채도 {s}%',
    'In der Suche Statistik-Fragen an {ki} stellen':
        '검색에서 {ki}에게 통계 질문하기',
    'Kasten ausserhalb des Bildes':
        '이미지 밖의 상자',
    'Kippen':
        '상하 반전',
    'Noch keine Runden – {ki} hätte nichts zum Auswerten.':
        '아직 라운드가 없습니다 – {ki}가 볼 것이 없습니다.',
    'Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.':
        '라운드가 너무 적습니다 – {ki}에게는 {n}라운드부터 통계를 보냅니다.',
    'Der Update-Ordner ist ein Link – Download abgelehnt.':
        '업데이트 폴더가 링크입니다 – 다운로드를 거부했습니다.',
    'YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: 로그인 실패({error}) – 클라이언트 ID와 클라이언트 보안 비밀번호를 확인하고 ‘YouTube에 연결’을 한 번 더 클릭하세요.',
    'Schickt deine Bitte und das Bild, wie es hier zu sehen ist (bereits zensierte Bereiche bleiben zensiert), an {ki}; nichts wird geändert, bevor du übernimmst.':
        '요청과 여기 보이는 이미지(이미 가린 영역은 가려진 채로)를 {ki}에게 보냅니다. 적용하기 전에는 아무것도 바뀌지 않습니다.',
    'Schickt die Frage und Zähler/Quoten deiner Runden an {ki} – keine einzelne Runde, keine Namen':
        '질문과 내 라운드의 개수/비율을 {ki}에게 보냅니다 – 개별 라운드와 이름은 보내지 않음',
    'Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        '재생 헤드 위치의 이미지도 함께 보냅니다(축소, 이미 가린 영역은 가려진 채로) – 그러면 {ki}가 예를 들어 이름을 가릴 수 있습니다. 이미지에 플레이어 이름이 보일 수 있습니다.',
    'Spiegeln':
        '좌우 반전',
    'Spiegeln ohne Richtung':
        '방향 없는 반전',
    'Standbild mitsenden':
        '정지 화면 함께 보내기',
    'Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken':
        '클립 편집기에서 녹화의 정지 화면을 {ki}에게 보내기',
    'Um {deg}° drehen':
        '{deg}° 회전',
    'Vergisst den Vorschlag; das Bild bleibt, wie es ist.':
        '제안을 버립니다. 이미지는 그대로 유지됩니다.',
    'Zensur nur mit Standbild':
        '가리기는 정지 화면이 있을 때만',
    'Zensur: {style}':
        '가리기: {style}',
    'Zuschneiden auf {w} × {h} %':
        '{w} × {h}%로 자르기',
    'unbekannte Art der Zensur':
        '알 수 없는 가리기 방식',
    'unbekannter Schritt':
        '알 수 없는 단계',
    'z. B. Spielernamen verpixeln, auf 16:9 zuschneiden, etwas heller':
        '예: 플레이어 이름 픽셀화, 16:9로 자르기, 조금 더 밝게',
    'zu viele Kästen':
        '상자가 너무 많음',
    'Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf „Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.':
        '이미지 편집기에 ‘{ki}’ 탭을 표시합니다: 이미지에 원하는 작업(이름 픽셀화, 자르기, 밝게)을 쓰고 ‘제안’을 누르면 요청과 축소된 이미지가 {ki}에게 갑니다. 이미지에 플레이어 이름이 보일 수 있으며, 이미 가린 영역은 가려진 채로 유지됩니다.',
    'Erlaubt im grossen Clip-Editor das Häkchen „Standbild mitsenden“: dann geht das Bild an der Abspielposition mit, und {ki} kann z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        '큰 클립 편집기에서 ‘정지 화면 함께 보내기’ 체크를 허용합니다: 그러면 재생 헤드 위치의 이미지가 함께 가며, {ki}가 예를 들어 이름을 가릴 수 있습니다. 이미지에 플레이어 이름이 보일 수 있습니다.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner Runden je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        '검색(Ctrl+F)에 ‘통계에 대해 {ki}에게 묻기’ 행을 표시합니다. 질문과 역할, 살인마, 맵, 지역, 시간대별 내 라운드의 개수/비율이 전송됩니다 – 개별 라운드나 플레이어 이름은 보내지 않습니다.',
    'Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).':
        '시작: 프로그램 시작 {total}초 후 창 준비됨(그중 Python까지 {before}초).',
    'Haiku – am günstigsten':
        'Haiku – 가장 저렴',
    'Zuletzt benutzt: {model}.':
        '마지막 사용: {model}.',
    'Opus – am genauesten':
        'Opus – 가장 정확',
    'Sonnet – halber Preis':
        'Sonnet – 절반 가격',
    'Modell':
        '모델',
    'Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat {month}. Abgerechnet wird in der {ki_site}.':
        '비용(정가 기준 추정): 이번 세션 요청 {n}개에 {session}, 이번 달 {month}. 결제는 {ki_site}에서 이루어집니다.',
    '{ki}: Welcher Build läuft am besten?':
        '{ki}: 어떤 빌드가 가장 좋나요?',
    '{ki}: Woche zusammenfassen':
        '{ki}: 이번 주 요약',
    'Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?':
        '이번 주를 지난주와 비교해 요약해 줘: 무엇이 더 좋아졌고 무엇이 더 나빠졌어?',
    'Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?':
        '내 퍼크 중 어떤 것이 가장 효과가 좋아? 살인마와 생존자를 따로 알려 줘.',
    'Fog Scout ist abgestürzt':
        'Fog Scout가 중단되었습니다',
    'Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.':
        'Fog Scout가 {when}에 예기치 않게 종료되었습니다. ‘진단 정보 복사’를 누르면 중단 위치가 담긴 보고서가 클립보드에 복사됩니다 – GitHub나 채팅에서 알릴 때 쓰세요. 보고서에는 키, 곡 제목, 서버 주소가 들어 있지 않습니다.',
    '{ki} hat keine Stelle gefunden, die heraussticht.':
        '{ki}가 눈에 띄는 순간을 찾지 못했습니다.',
    '{ki} sieht sich {n} Standbilder an …':
        '{ki}가 정지 화면 {n}개를 보는 중 …',
    'Highlights finden':
        '하이라이트 찾기',
    'Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu drei Stellen für einen Short. Die Bilder können Spielernamen zeigen.':
        '편집의 작은 정지 화면(고르게 분포 및 F8 표시 위치, 이미 가린 영역은 가려진 채로)을 {ki}에게 보냅니다. {ki}가 쇼츠용 순간을 최대 세 개 알려 줍니다. 이미지에 플레이어 이름이 보일 수 있습니다.',
    'Schlägt vor, nur diesen Teil zu behalten – erst „Übernehmen“ ändert den Schnitt.':
        '이 부분만 남기도록 제안합니다 – ‘적용’을 눌러야 편집이 바뀝니다.',
    'Namen beim Zuschauen':
        '관전 중 이름',
    'Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben.':
        '관전 중 DBD가 이름을 표시하는 곳에 상자를 놓습니다: 왼쪽의 더 위쪽 목록과 위쪽 가운데의 이름 – 필요하면 옮기세요.',
    'Setzt einen Kasten dorthin, wo DBD im Match die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        '매치에서 DBD가 생존자 이름을 표시하는 곳(게임 화면 왼쪽 아래)에 상자를 놓습니다 – 필요하면 옮기세요.',
    'Aufnahme zeigen':
        '녹화 보기',
    'Aufnahme abspielen':
        '녹화 재생',
    'Zu dieser Runde gibt es keine Aufnahme.':
        '이 라운드의 녹화가 없습니다.',
    'Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet.':
        '이 라운드의 녹화가 녹화 페이지의 필터로 숨겨져 있습니다.',
    'Sitzungen':
        '세션',
    'Killer/Survivor':
        '살인마/생존자',
    '{n} K':
        '{n} K',
    '{n} S':
        '{n} S',
    'Ø Dauer einer Sitzung':
        '세션 Ø 길이',
    'Ø Runden je Sitzung':
        '세션당 Ø 라운드',
    'Ø Warten':
        'Ø 대기',
    'Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung unter „Letzte Runden“.':
        '세션은 라운드 없이 {n}분이 지나면 끝납니다. 위의 필터가 적용됩니다 – 역할 필터가 있으면 세션에는 그 역할의 라운드만 집계됩니다. Ø 처치, 탈출, BP는 통계 페이지 기준. 더블 클릭하면 ‘최근 라운드’에 세션의 라운드가 표시됩니다.',
    'Blutpunkte-Stand – letzter Wert {per}':
        '블러드포인트 잔액 – 마지막 값 {per}',
    'Cap erreicht':
        '한도 도달',
    'Cap in ≈ {n} Runden':
        '약 {n}라운드 후 한도',
    'Cap: {cap}':
        '한도: {cap}',
    'Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.':
        '아직 읽은 블러드포인트 잔액이 없습니다 – 라운드 후 로비에서 가져옵니다.',
    '{when}: Stand {bp} BP':
        '{when}: 잔액 {bp} BP',
    '+{n} Level':
        '+{n}레벨',
    '+{n} P':
        '+{n} P',
    'Eine Zeile oben anklicken, um den Verlauf zu sehen.':
        '위에서 행을 클릭하면 추세를 볼 수 있습니다.',
    'Keine Matches mit Prestige in dieser Auswahl.':
        '이 선택에는 프레스티지가 있는 매치가 없습니다.',
    'Level':
        '레벨',
    'Matches':
        '매치',
    'Noch kein Prestige in dieser Auswahl – es kommt aus den Match-Daten (Userscript ab Version 3).':
        '이 선택에는 아직 프레스티지가 없습니다 – 매치 데이터(유저스크립트 버전 3 이상)에서 가져옵니다.',
    'Prestige':
        '프레스티지',
    'Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: Level pro Woche in den letzten {days} Tagen – daraus folgt die Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur Charaktere aus deinen Match-Daten.':
        '행을 클릭하면 그 캐릭터의 추이가 표시됩니다. 속도: 최근 {days}일 동안의 주당 레벨이며, 이를 바탕으로 다음 위신 단계까지의 시간을 추정합니다. 매치 데이터에 있는 캐릭터만 집계합니다.',
    'Prestige von {name} {per}':
        '{name}의 프레스티지 {per}',
    'Zuletzt':
        '마지막 플레이',
    'Zuwachs':
        '상승',
    '{when}: Prestige {p} · Level {level}':
        '{when}: 프레스티지 {p} · 레벨 {level}',
    '+{n} weitere':
        '+{n}개 더',
    'Charaktere':
        '캐릭터',
    'Höchster':
        '최고',
    'Level diese Woche':
        '이번 주 레벨',
    'Main':
        '메인',
    'Meilenstein: {name} ist jetzt Prestige {p}':
        '달성: {name}이(가) 이제 프레스티지 {p}입니다',
    'Nächstes P':
        '다음 P',
    'P100 erreicht':
        'P100 달성',
    'Prestige gesamt':
        '프레스티지 합계',
    'alle Charaktere':
        '모든 캐릭터',
    'seit Montag':
        '월요일부터',
    '{k} Killer · {s} Survivor':
        '살인마 {k} · 생존자 {s}',
    '{name} ist jetzt Prestige {p}':
        '{name}이(가) 이제 프레스티지 {p}입니다',
    '{name} · Level {level}':
        '{name} · 레벨 {level}',
    '{n} Level/Woche':
        '주당 {n}레벨',
    '≈ 1 Tag':
        '≈ 1일',
    '≈ 1 Woche':
        '≈ 1주',
    '≈ {n} Tage':
        '≈ {n}일',
    '≈ {n} Wochen':
        '≈ {n}주',
    '{n} Charaktere':
        '캐릭터 {n}명',
    'P100':
        'P100',
    '{n}× Killer':
        '살인마 {n}회',
    '{n}× Survivor':
        '생존자 {n}회',
    '{n}× Farming':
        '파밍 {n}회',
    '{n}× Custom Game':
        '사용자 지정 게임 {n}회',
    '{n}× ohne Rolle':
        '역할 없음 {n}회',
    'Zeigt, was diese Kachel zählt':
        '이 타일이 무엇을 세는지 보여 줍니다',
    'Diese Runden sind durch die Filter der Statistik ausgeblendet.':
        '이 라운드들은 통계 필터로 숨겨져 있습니다.',
    'Automatisch (zuletzt benutztes Gerät)':
        '자동(마지막으로 사용한 장치)',
    'Dunkle Fläche hinter den Eingaben':
        '입력 뒤 어두운 영역',
    'EINGABEN':
        '입력',
    'Eingaben im Spiel':
        '게임 내 입력',
    'Gamepad':
        '게임패드',
    'Gerät':
        '장치',
    'Tastatur und Maus':
        '키보드와 마우스',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.':
        '키 뒤에 모서리가 둥근 반투명 어두운 영역.',
    'wartet auf eine Runde':
        '라운드를 기다리는 중',
    'Eingaben mit der Aufnahme speichern (für den Clip-Editor)':
        '녹화와 함께 입력 저장(클립 편집기용)',
    'Gelesen werden nur W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad – nur während einer Runde und nur, solange DBD vorne ist. Gesendet wird nichts; gespeichert nur mit dem Häkchen oben, als Datei neben der eigenen Aufnahme.':
        'W, A, S, D, Q, E, R, Space, Shift, Ctrl, 마우스 버튼, 게임패드만 읽습니다 – 라운드 중에만, DBD가 맨 앞에 있을 때만. 아무것도 전송하지 않으며, 위 상자를 켰을 때만 내 녹화 옆에 파일로 저장합니다.',
    'Aus der Datei neben der Aufnahme (Overlay › Eingaben › „Eingaben mit der Aufnahme speichern“). Clips aus F8 haben keine.':
        '녹화 옆의 파일에서(오버레이 › 입력 › ‘녹화와 함께 입력 저장’). F8 클립에는 없습니다.',
    'Die Karte mit den gedrückten Tasten der Runde kommt ins fertige Video – an der gewählten Ecke, im Takt des Schnitts (Tempo und Rückwärts eingerechnet).':
        '라운드 중 누른 키를 보여 주는 카드가 완성된 동영상에 들어갑니다 – 선택한 모서리에, 편집에 맞춰(속도와 역재생 포함).',
    'Dunkle Fläche hinter den Tasten':
        '키 뒤 어두운 영역',
    'Ecke':
        '모서리',
    'Eine halb durchsichtige dunkle Fläche hinter der Karte.':
        '카드 뒤의 반투명 어두운 영역.',
    'Eingaben im Export zeigen':
        '내보내기에 입력 표시',
    'Höhe der Karte im Verhältnis zur Bildhöhe.':
        '화면 높이에 대한 카드의 높이.',
    'Welche Ansicht die Karte zeigt – automatisch das Gerät, das gerade benutzt wurde.':
        '카드가 보여 줄 장치 – 자동이면 방금 사용한 장치.',
    'Wo die Karte im Bild liegt.':
        '화면에서 카드의 위치.',
    '{ki} baut einen Short aus {n} Standbildern …':
        '{ki}가 정지 화면 {n}개로 쇼츠를 만드는 중 …',
    'Clip um Moment':
        '순간 주변 클립',
    'Der Schnitt hat sich inzwischen geändert – bitte noch einmal.':
        '그사이에 편집이 바뀌었습니다 – 다시 시도하세요.',
    'Der Schnitt wird der markierte Moment ({before} s davor bis {after} s danach).':
        '편집이 선택한 순간({before}초 전부터 {after}초 후까지)이 됩니다.',
    'Die Bilder liessen sich nicht lesen.':
        '이미지를 읽을 수 없습니다.',
    'F8-Marke':
        'F8 표시',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden.':
        '지금은 할 수 없습니다 – 현재 편집을 먼저 마치세요.',
    'Kein Ladebildschirm am Anfang oder Ende gefunden.':
        '시작이나 끝에서 로딩 화면을 찾지 못했습니다.',
    'Kein Leerlauf gefunden.':
        '아무 입력 없는 구간을 찾지 못했습니다.',
    'Ladebildschirm abschneiden':
        '로딩 화면 잘라내기',
    'Leerlauf kürzen':
        '입력 없는 시간 줄이기',
    'Momente':
        '순간',
    'Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst „Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen.':
        '찾은 순간(키, 게임 소리, F8 표시에서 – 숫자로만)의 정지 화면과 편집 정보를 {ki}에게 보냅니다. {ki}가 쇼츠 전체 – 범위, 슬로 모션, 제목, 자막 – 를 제안합니다. ‘적용’을 눌러야 편집이 바뀝니다. 이미지에 플레이어 이름이 보일 수 있습니다.',
    'Schneidet Stellen heraus, an denen mindestens {n} s nichts gedrückt war (aus den Eingaben der Aufnahme) – ein Schritt zum Rückgängigmachen.':
        '{n}초 이상 아무 키도 누르지 않은 구간을 잘라냅니다(녹화의 입력 기준) – 한 번에 실행 취소 가능.',
    'Sehe mir Anfang und Ende an …':
        '시작과 끝을 확인하는 중 …',
    'Short vorschlagen':
        '쇼츠 제안',
    'Sieht sich die ersten und letzten {n} s an und schneidet einen schwarzen Anfang oder ein schwarzes Ende weg – ein Schritt zum Rückgängigmachen.':
        '처음과 마지막 {n}초를 보고 검은 시작이나 끝을 잘라냅니다 – 한 번에 실행 취소 가능.',
    'laut':
        '소리 큼',
    'viele Tasten':
        '많은 키',
    '{n} Leerlauf-Stelle(n) gekürzt ({seconds} s) – Strg+Z macht es rückgängig.':
        '입력 없는 구간 {n}개 줄임({seconds}초) – Ctrl+Z로 되돌립니다.',
    '{n} schwarze Stelle(n) abgeschnitten ({seconds} s) – Strg+Z macht es rückgängig.':
        '검은 구간 {n}개 잘라냄({seconds}초) – Ctrl+Z로 되돌립니다.',
    'Anordnen':
        '배치',
    'Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · Tab = nächstes Element · Esc = fertig':
        '배치 중 – 게임에서도: 요소 끌기 · 화살표 키 = 미세 조정(Shift = 10px) · Tab = 다음 요소 · Esc = 완료',
    'Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. Strg+Mausrad ändert die Grösse, Esc beendet.':
        '배치: 모든 요소를 마우스로 끌어 옮기세요 – 미리 보기에서도, 게임에서 바로도. Ctrl+휠로 크기를 바꾸고 Esc로 끝냅니다.',
    'Automatisch: im schwarzen Rand neben dem Spielbild bzw. neben dem DBD-Fenster. Frei platzieren: „Anordnen“ oder eine Schnellposition.':
        '자동: 게임 화면 옆 또는 DBD 창 옆의 검은 여백에. 자유롭게 배치하려면: ‘배치’ 또는 빠른 위치.',
    'CPU, GPU, RAM':
        'CPU, GPU, RAM',
    'Callout-Karte der Map':
        '맵의 콜아웃 맵',
    'Die Linien in der Vorschau mit „Anordnen“ ziehen – Karte, Systemwerte, Heute und Musik bleiben im Balken dazwischen.':
        '‘배치’로 미리 보기에서 선을 끄세요 – 맵, 시스템 값, 오늘, 음악은 여백 안에서 그 사이에 머뭅니다.',
    'Elemente':
        '요소',
    'Entsperren: wieder verschiebbar':
        '잠금 해제: 다시 옮길 수 있음',
    'Fokus':
        '포커스',
    'Frei platzieren: „Anordnen“, eine Schnellposition oder Vorgabe „eigene Position“.':
        '자유롭게 배치하려면: ‘배치’, 빠른 위치 또는 ‘사용자 지정 위치’ 설정.',
    'Gesperrt – erst entsperren':
        '잠김 – 먼저 잠금을 해제하세요',
    'Gilt für alle Elemente':
        '모든 요소에 적용',
    'Grenzen und Platz':
        '경계와 공간',
    'Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen':
        '경계선: 여백 안의 요소가 닿을 수 있는 곳까지 끄세요',
    'Grösse und Deckkraft':
        '크기와 불투명도',
    'Grösse von {name}: Ecke ziehen':
        '{name}의 크기: 모서리를 끄세요',
    'Klick auf ein Element wählt es. Mit „Anordnen“: Element ziehen = verschieben (der gestrichelte Rahmen zeigt, wo es landet), an der Ecke ziehen oder Strg+Mausrad = Grösse, Rechtsklick = Menü. Ende mit „Fertig“ oder Esc.':
        '요소를 클릭하면 선택됩니다. ‘배치’에서: 요소 끌기 = 이동(점선 프레임이 놓일 위치를 표시), 모서리 끌기 또는 Ctrl+휠 = 크기, 오른쪽 클릭 = 메뉴. ‘완료’ 또는 Esc로 끝냅니다.',
    'Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel':
        '클릭으로 요소 선택 · ‘배치’로 이동 켜기 – 여기와 게임에서',
    'Klick wählt {name}':
        '클릭하면 {name} 선택',
    'Layout für {size}':
        '{size}의 레이아웃',
    'Läuft gerade':
        '지금 재생 중',
    'Mitte':
        '가운데',
    'Nach {where} legen (mit Rand)':
        '{where}에 배치(여백 포함)',
    'Runden und Zeit heute':
        '오늘의 라운드와 시간',
    'Schnellposition':
        '빠른 위치',
    'Sperren':
        '잠금',
    'Sperren: im Modus „Anordnen“ nicht mehr verschiebbar':
        '잠금: ‘배치’에서 더 이상 옮겨지지 않음',
    'Stil, Abstand, Grenzen':
        '스타일, 간격, 경계',
    'Tasten und Gamepad':
        '키와 게임패드',
    'Timer, Bilanz, Server':
        '타이머, 기록, 서버',
    'Verhalten':
        '동작',
    'Zeilen':
        '행',
    'Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)':
        '자동 위치로 돌아가기(검은 여백, 다른 요소 옆)',
    'eigener Platz':
        '사용자 지정 위치',
    'eingerastet':
        '맞춰짐',
    'graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        '여백의 회색 선 = 경계(꺼짐) – 끌면 켜집니다',
    'links Mitte':
        '왼쪽 가운데',
    'oben Mitte':
        '위쪽 가운데',
    'rastet an Mitte, Balken und anderen ein (Alt = frei)':
        '가운데, 여백, 다른 요소에 맞춰짐(Alt = 자유)',
    'rechts Mitte':
        '오른쪽 가운데',
    'unten Mitte':
        '아래쪽 가운데',
    '{name} entsperrt.':
        '{name} 잠금 해제됨.',
    '{name} gesperrt – bleibt beim Anordnen, wo es ist.':
        '{name} 잠김 – 배치 중에도 그 자리에 머뭅니다.',
    '{name} ist gesperrt – das Schloss in der Liste löst es':
        '{name}이(가) 잠겨 있습니다 – 목록의 자물쇠로 해제하세요',
    '{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü':
        '{name}: 끌기 = 이동 · 모서리 또는 Ctrl+휠 = 크기 · 오른쪽 클릭 = 메뉴',
    'Üblicher Platz':
        '기본 위치',
    '„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.':
        '‘오버레이 테스트’는 맵을 바로 보여 주며, ‘배치’로 그 위치에 끌어 놓을 수 있습니다.',
    'Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. Esc oder nochmal klicken beendet es.':
        '미리 보기만: 목록과 설정을 치우고 탐색을 좁게 – 전체 영역을 배치에 사용합니다. Esc 또는 다른 클릭으로 끝냅니다.',
    'Englisch':
        '영어',
    'Deutsch':
        '독일어',
    'Französisch':
        '프랑스어',
    'Spanisch':
        '스페인어',
    'Spanisch (Mexiko)':
        '스페인어(멕시코)',
    'Italienisch':
        '이탈리아어',
    'Polnisch':
        '폴란드어',
    'Portugiesisch (Brasilien)':
        '포르투갈어(브라질)',
    'Türkisch':
        '튀르키예어',
    'Spielsprache selbst erkennen und anhaken':
        '게임 언어를 자동으로 감지해 선택',
    'Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.':
        "게임 언어 {lang} 감지됨(배너 '{text}') – 자동으로 선택했습니다.",
    'Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. Nur am Rundenstart, nie mitten im Match.':
        'DBD가 여기서 선택하지 않은 언어로 실행 중이고 맵 배너가 그 언어의 맵과 명확히 일치하면 Fog Scout가 해당 언어를 자동으로 선택합니다. 맵은 같은 라운드에서 바로 표시됩니다. 라운드 시작 시에만 작동하며 매치 도중에는 작동하지 않습니다.',
    'Russisch':
        '러시아어',
    'Chinesisch (vereinfacht)':
        '중국어(간체)',
    'Chinesisch (traditionell)':
        '중국어(번체)',
    'Japanisch':
        '일본어',
    'Koreanisch':
        '한국어',
    'Zuordnen zu':
        '지정 대상',
    'Gruppieren nach':
        '그룹 기준',
    'Killer-Perk {n}':
        '살인마 퍽 {n}',
    'Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst du unter „Standbild“ ein oder ziehst seinen Rand.':
        '정지 화면에는 자를 시작과 끝이 없습니다 – 길이는 „정지 화면“에서 설정하거나 가장자리를 끌어 조정하세요.',
    '100 % entkommen · leer = weniger als {n} Runden':
        '100 % 탈출 · 빈칸 = {n}라운드 미만',
    '{row} · {column}: {value} ({n} Runden)':
        '{row} · {column}: {value} ({n}라운드)',
    'Verbindung und Ergebnis':
        '연결과 결과',
    'Verbindung':
        '연결',
    'Killer-Runden':
        '킬러 라운드',
    'Survivor-Runden':
        '생존자 라운드',
    'BP ohne':
        '없을 때 BP',
    'Perk-Paar':
        '퍼크 조합',
    'Form':
        '컨디션',
    'Runde der Sitzung':
        '세션 내 라운드',
    'Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): Lässt du nach ein paar Runden nach?':
        '통계 페이지의 결과를 요일과 시간대({h}시간 단위)별로 – 한 칸에 최소 {n}라운드가 필요합니다. 아래는 세션 안에서 라운드의 순서별 결과({m}분 동안 라운드가 없으면 세션 종료): 몇 라운드 뒤에 컨디션이 떨어지나요?',
    'Überleben':
        '생존',
    'Ø überlebt':
        '평균 생존',
    'Gegnerischer Killer':
        '상대 킬러',
    'Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur Survivor-Matches, die beide Werte kennen.':
        '생존자로서 매치의 얼마를 버텼는지: 매치 안에서의 내 시간을 통계 페이지의 전체 매치 길이로 나눈 값(유저스크립트 버전 3 이상). 두 값이 모두 있는 생존자 매치만.',
    'Ping unter {n} ms':
        '핑 {n} ms 미만',
    'Ping {lo}–{hi} ms':
        '핑 {lo}–{hi} ms',
    'Ping über {n} ms':
        '핑 {n} ms 초과',
    'mit Aussetzern':
        '끊김 있음',
    'ohne Aussetzer':
        '끊김 없음',
    'Killer – Ø Kills nach Wochentag und Uhrzeit':
        '킬러 – 요일·시간대별 평균 킬',
    'Survivor – Anteil entkommen nach Wochentag und Uhrzeit':
        '생존자 – 요일·시간대별 탈출 비율',
    'Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von dort (Einstellungen → Match-Daten).':
        '이 선택에는 아직 통계 페이지 결과가 있는 라운드가 없습니다 – 킬과 탈출은 거기서 옵니다(설정 → 매치 데이터).',
    '{n}. Runde':
        '{n}번째 라운드',
    'ab der {n}. Runde':
        '{n}번째 라운드부터',
    "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "이 선택에는 아직 전체 길이가 있는 생존자 매치가 없습니다 – 통계 페이지는 유저스크립트 버전 3부터 제공합니다(설정 → 매치 데이터 → 공식 매치 데이터 → ‘스크립트 설치’).",
    '{share} des Matches':
        '매치의 {share}',
    '{n} Survivor-Matches':
        '생존자 매치 {n}개',
    'Killer – Median Wartezeit {per}':
        '킬러 – 대기 시간 중앙값 {per}',
    'Survivor – Median Wartezeit {per}':
        '생존자 – 대기 시간 중앙값 {per}',
    '{when}: Median {time} · {n} Runden':
        '{when}: 중앙값 {time} · {n}라운드',
    'Keine Wartezeiten dieser Rolle in dieser Auswahl.':
        '이 선택에는 이 역할의 대기 시간이 없습니다.',
    'Zeile FPS (HWiNFO)':
        'FPS 행 (HWiNFO)',
    'Punkte-Ansicht': '점수 표시',
    'Ringe mit Symbolen': '아이콘 링',
    'Balken': '막대',
    'Eine Zeile': '한 줄',
    'Gezählte Punkte je Kategorie (Score Events)': '카테고리별 집계 점수(점수 이벤트)',
    'Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts (BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).':
        '타이머 아래에 오른쪽 위 점수 이벤트에서 집계한 이번 라운드의 카테고리별 점수를 표시합니다(BRU/DEV/HUN/SAC 또는 OBJ/SUR/ALT/BOL, 천 단위; MAX = 카테고리 가득 참).',
    'Zuletzt auf dieser Map (Datum, Ergebnis)':
        '이 맵에서 마지막 (날짜, 결과)',
    'Serie der laufenden Sitzung (ab 3K / Entkommen)':
        '현재 세션의 연속 기록 (3K 이상 / 탈출)',
    'Zuletzt hier: {date} · {result}':
        '마지막으로 여기: {date} · {result}',
    'Zuletzt hier: {date}':
        '마지막으로 여기: {date}',
    '{n} × ENTKOMMEN':
        '{n} × 탈출',
    'SERIE ':
        '연속 ',
    'Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.':
        '시스템 값의 이 행 켜기/끄기: 초당 프레임 수, HWiNFO가 측정할 때만 (HWiNFO 공유 메모리에서 읽으며 게임에서는 절대 읽지 않음). 기본값은 꺼짐.',
    'Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.':
        '전적 아래에 이 맵을 마지막으로 플레이한 날짜를 표시합니다. 해당 라운드가 통계 페이지 데이터와 연결되어 있으면 결과(킬 수 또는 탈출)도, 아니면 날짜만 표시합니다.',
    'Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der laufenden Sitzung – Farming zählt nicht.':
        "'오늘'에 '연속' 행: 현재 세션에서 연속된 승리(킬러, 3킬 이상) 또는 탈출(생존자) 횟수 – 파밍은 포함되지 않습니다.",
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'GitHub-Limit erreicht – erneut ab {time}':
        'GitHub 한도에 도달했습니다 – {time}부터 다시 시도하세요',
    'Platz für ca. {n} Runden':
        '약 {n}라운드 분량의 공간',
    'Platz für ca. 1 Runde':
        '약 1라운드 분량의 공간',
    'Aufnahmen nachtragen …':
        '누락된 녹화 추가 …',
    'Aufnahmen nachtragen':
        '누락된 녹화 추가',
    'Marken-Clips abbrechen':
        '마크 클립 중지',
    'Marken als einzelne Clips speichern':
        '마크를 개별 클립으로 저장',
    'Während einer Aufnahme wird nichts nachgetragen.':
        '녹화 중에는 아무것도 추가하지 않습니다.',
    'Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner.':
        '녹화 중에는 아무것도 추가하지 않습니다 – OBS가 녹화 폴더에 쓰는 중입니다.',
    'Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, geschrieben in den letzten {days} Tagen).':
        "항목이 없는 동영상을 찾지 못했습니다(검색: 녹화 폴더와 'Farming', 최근 {days}일 이내에 기록됨).",
    '{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf (weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite Aufnahmen.':
        '녹화 폴더의 동영상 {n}개({size})가 어떤 녹화에도 속하지 않습니다:\n{list}\n\n맵 없는 녹화로 목록에 추가할까요? 파일 이름은 바뀌지 않으며, Fog Scout가 스스로 정리하는 일도 없습니다(공간이 부족할 때도, 파밍 기간이 지나도). 삭제는 녹화 페이지에서 직접만 할 수 있습니다.',
    'Nachtragen':
        '추가',
    'Marken-Clips: {done} von {total} …':
        '마크 클립: {total}개 중 {done}개 …',
    'Marken-Clips werden abgebrochen …':
        '마크 클립을 중지하는 중 …',
    'Marken-Clips werden vorbereitet …':
        '마크 클립을 준비하는 중 …',
    'Marken-Clips fehlgeschlagen: {error}':
        '마크 클립 실패: {error}',
    'Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.':
        '마크 클립: {made}개 저장, {there}개 이미 있음, {failed}개 실패.',
    'Aufnahmen nachgetragen: {n}':
        '추가된 녹화: {n}',
    'Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste.':
        '추가된 것이 없습니다 – 파일이 없어졌거나 이미 목록에 있습니다.',
    'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.':
        "녹화 폴더(및 'Farming')에서 어느 녹화에도 속하지 않는 최근 30일의 동영상(OBS 자체 이름이나 충돌 후 남은 파일 등)을 찾아, 확인 후 맵 없는 녹화로 추가합니다. 이름을 바꾸거나 삭제하지 않습니다.",
    'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.':
        "지금 자르는 클립 다음에 '마크를 개별 클립으로 저장'을 멈춥니다. 완성된 클립은 남습니다.",
    'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.':
        "라운드의 F8 마크마다 클립 하나를(인스턴트 클립과 같은 길이, 마크까지, 재인코딩 없이) 'Clips' 폴더에 잘라 냅니다. 클립이 이미 있는 마크는 건너뜁니다.",
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm.':
        '매치 시작 후 맵 배너를 인식하지 못했습니다 – “화면 스캔”({keys})으로 화면에서 맵 이름을 찾습니다.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf dem Bildschirm.':
        '매치 시작 후 맵 배너를 인식하지 못했습니다 – 제어 창의 “스캔”으로 화면에서 맵 이름을 찾습니다.',
    'Map nicht erkannt':
        '맵 인식 안 됨',
    'Wartezeit gegen EST.':
        '대기 시간 대 EST.',
    'Median Abweichung':
        '차이 중앙값',
    'Innerhalb ±1 min':
        '±1분 이내',
    'Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: + = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat.':
        '실제 대기 시간에서 검색 시작 시 DBD가 보여 주는 예상치 “EST.”를 뺀 값: + = 예상보다 오래 기다림. 프로그램이 검색을 본 라운드만.',
    'Ladezeit':
        '로딩 시간',
    'Ø Ladezeit':
        '평균 로딩',
    'Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit.':
        '로비를 찾은 때부터 로딩 화면이 끝날 때까지(로비 대기 포함) – 프로그램이 둘 다 본 경우에만. 커스텀 게임에는 로딩 시간이 없습니다.',
    'Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.':
        '이 선택에는 아직 대기 시간과 EST.가 모두 있는 라운드가 없습니다.',
    'Noch keine Ladezeiten in dieser Auswahl.':
        '이 선택에는 아직 로딩 시간이 없습니다.',
    'Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde':
        '경기 시작 후 맵 배너가 인식되지 않으면 알림',
    'Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.':
        '로딩 화면 1분 뒤에도 맵 배너가 없으면 Fog Scout가 라운드마다 한 번 「화면 스캔」으로 돕는 방법을 알려 줍니다. DBD가 앞에 있어도 소리와 알림이 나오며, 사용자 지정 게임에서는 알리지 않습니다.',
    # 1.57: the other survivors' loadouts
    'Als Survivor zeigt Dead by Daylight im Pausenmenü (Esc), was die anderen Survivor mitnehmen. Fog Scout liest das nur aus dem Bild, solange das Menü offen ist (ein paar Blicke je Runde), und zeigt die Perks danach als Raute neben jedem Mitspieler – Item und Add-ons auf Wunsch daneben. Als Killer zeigt das Menü nur die Opfergaben der Survivor – die stehen dann neben ihnen. Nichts wird gespeichert oder gesendet; Spielernamen liest es nur, um gleich aussehende Survivor auseinanderzuhalten, und nur im Arbeitsspeicher. Einmal kurz Esc drücken reicht.':
        '생존자일 때 Dead by Daylight의 일시정지 메뉴(Esc)에 다른 생존자들의 장비가 표시됩니다. Fog Scout는 메뉴가 열려 있는 동안 화면에서만 읽고(라운드당 몇 번), 이후 각 팀원 옆에 퍽을 마름모로 표시합니다 – 원하면 아이템과 애드온도 옆에 표시합니다. 살인마일 때는 메뉴에 생존자의 공물만 표시되며, 그것을 각 생존자 옆에 표시합니다. 아무것도 저장하거나 전송하지 않습니다. 플레이어 이름은 똑같이 생긴 생존자를 구분할 때만, 메모리에서만 읽습니다. Esc를 한 번 누르면 충분합니다.',
    'Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.':
        '매치 중 Esc를 한 번 누르세요 – Fog Scout가 메뉴 화면에서 다른 생존자의 로드아웃(살인마일 때는 공물)을 읽어 그 옆에 표시합니다. 아무것도 저장하거나 보내지 않습니다.',
    'Opfergabe neben den Perks':
        '퍽 옆에 공물',
    'Item und Add-ons neben den Perks':
        '퍽 옆에 아이템과 애드온',
    'LOADOUTS':
        '로드아웃',
    'Loadouts':
        '로드아웃',
    'Loadouts der Mitspieler':
        '팀원 로드아웃',
    'Loadouts der Mitspieler aus dem Menü gelesen ({n} Perks).':
        '메뉴에서 팀원 로드아웃을 읽었습니다(퍽 {n}개).',
    'Opfergaben der Survivor aus dem Menü gelesen ({n}).':
        '메뉴에서 생존자 공물을 읽었습니다({n}개).',
    'Neben der Survivor-Liste':
        '생존자 목록 옆',
    'Perks der Mitspieler':
        '팀원 퍽',
    # 1.57.3: the loadouts' look
    'In einer Reihe':
        '한 줄로',
    'Bild aus dem Menü (wie im Spiel)':
        '메뉴의 이미지 (게임과 동일)',
    'Erkannte Perks (eigene Icons)':
        '인식된 퍽 (자체 아이콘)',
    'Raute (2×2)':
        '마름모 (2×2)',
    'Unter dem Namen':
        '이름 아래',
    'Neben der Liste stehen die Perks als Raute, unter dem Namen in einer Reihe; die Darstellung ist an einer eigenen Position wählbar.':
        '목록 옆에서는 퍽이 마름모로, 이름 아래에서는 한 줄로 표시됩니다. 표시 방식은 직접 정한 위치에서만 선택할 수 있습니다.',
    # 1.57.4: offerings
    'Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.':
        '공물을 퍽 옆에 작은 육각형으로 표시하고, 숨긴 공물은 „?“로 표시합니다. 살인마일 때는 생존자의 공물만 보이므로 이 체크가 없으면 아무것도 표시되지 않습니다.',
    'Das Item und seine zwei Add-ons als kleine Felder neben den Perks.':
        '아이템과 두 애드온을 퍽 옆에 작은 사각형으로 표시합니다.',
    # 1.57.49: on / off switches of the overlay elements
    'Ein oder aus':
        '켜기/끄기',
    'Ein – zum Ausschalten klicken':
        '켜짐 – 클릭하면 꺼짐',
    'Aus – zum Einschalten klicken':
        '꺼짐 – 클릭하면 켜짐',
    'Infos im Overlay eingeblendet.':
        '오버레이에 정보를 표시합니다.',
    'Infos im Overlay ausgeblendet.':
        '오버레이에서 정보를 숨깁니다.',
    'Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        '지금은 다시 시작할 수 없습니다: 라운드 진행 중이거나 OBS가 녹화 중이거나 클립을 저장하는 중입니다. 나중에 다시 시도하세요.',
    "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen.":
        "녹화가 검은 화면입니다 – 오버레이만 있고 게임 화면이 없습니다({n}번째 연속 라운드): {file}. OBS가 DBD를 더 이상 보여 주지 않습니다: DBD나 OBS를 다시 시작하고, DBD의 그래픽 설정에서 ‘창 모드 전체 화면’을 선택하세요.",
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten.':
        '녹화에 정지된 화면만 있습니다({n}번째 연속 라운드): {file}. OBS가 실행 중인 게임을 녹화하지 않습니다 – 멈춘 창이거나 다른 창(예: 런처)입니다: DBD나 OBS를 다시 시작하세요.',
    'Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert (ohne Zugangsdaten). Das Programm startet danach neu.':
        '모든 설정을 초기 상태로 되돌릴까요? 라운드, 매치 데이터, 내 이미지와 메모는 유지됩니다. 현재 설정은 먼저 backup에 저장됩니다(자격 증명 제외). 그 후 프로그램이 다시 시작됩니다.',
    'settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.':
        'settings.json: 맞지 않는 값을 기본값으로 바꿨습니다: {names}.',
    'Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als settings.json.broken erhalten. Danach Fog Scout neu starten.':
        '설정을 기본값으로 되돌릴까요? 이전 파일은 settings.json.broken으로 남습니다. 그런 다음 Fog Scout를 다시 시작하세요.',
    'Die Einstellungen konnten nicht zurückgesetzt werden.':
        '설정을 초기화할 수 없습니다.',
    'Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).':
        '설정을 저장할 수 없습니다 – 아무것도 초기화하지 않았습니다({error}).',
    'Einstellungen vor dem Zurücksetzen gesichert: {name}':
        '초기화 전에 설정을 저장했습니다: {name}',
    'Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'OBS와 함께 쓰면 Fog Scout가 라운드마다 자동으로 녹화하고 맵과 역할로 이름을 붙입니다. F8로 클립을 저장하고 편집기에서 자릅니다.',
    # 1.57.73: the overlay element "Diagramme" (charts.py, app_charts.py)
    'Altruismus':
        '이타심',
    'BLOODPOINTS':
        '블러드포인트',
    'Bilanz auf dieser Map':
        '이 맵의 전적',
    'Bloodpoints bis zur Obergrenze':
        '상한까지의 블러드포인트',
    'Brutalität':
        '잔혹함',
    'CPU':
        'CPU',
    'CPU-Last':
        'CPU 사용률',
    'DIAGRAMME':
        '차트',
    'DIESE MAP':
        '이 맵',
    'Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor tot oder entkommen.':
        '이번 라운드 맵에서 같은 역할로 한 내 라운드: 킬러는 0~4킬 횟수, 생존자는 사망 또는 탈출.',
    'Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.':
        '로비에서 마지막으로 읽은 블러드포인트 잔액을 상한 500만까지 막대로 표시.',
    'Diagramme':
        '차트',
    'Die Auslastung des Prozessors in den letzten zehn Minuten.':
        '최근 10분 동안의 프로세서 사용률.',
    'Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).':
        '최근 10분의 FPS – HWiNFO 실행 중일 때만(시스템 값과 동일).',
    'Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.':
        '오늘 킬러 라운드별 킬 수, 최신은 밝게 – 통계 페이지의 매치 데이터에서.',
    'Die Temperatur der Grafikkarte in den letzten zehn Minuten.':
        '최근 10분 동안의 그래픽 카드 온도.',
    'Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte (Einstellungen → Erkennung).':
        '오른쪽 위에서 센 역할별 카테고리 점수, 10,000에서 가득 – 점수 집계가 필요합니다(설정 → 인식).',
    'Dunkle Fläche hinter den Diagrammen':
        '차트 뒤 어두운 영역',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.':
        '차트 뒤에 모서리가 둥근 반투명 어두운 영역.',
    'LETZTE 10':
        '최근 10',
    'FPS':
        'FPS',
    'FPS-Verlauf (HWiNFO)':
        'FPS 추이(HWiNFO)',
    'Letzte 10 Runden (gut, mittel, schlecht)':
        '최근 10라운드(좋음, 보통, 나쁨)',
    'GPU':
        'GPU',
    'Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, leerer Ring: noch ohne Match-Daten.':
        '초록: 킬러 3킬 이상 / 생존자 탈출, 회색: 2킬, 빨강: 그보다 적음 / 사망, 빈 원: 아직 매치 데이터 없음.',
    'Hinterlist':
        '교활함',
    'Höchstens {n} Diagramme auf einmal – mehr passt nicht in den Balken.':
        '한 번에 최대 {n}개의 차트 – 더는 검은 띠에 들어가지 않습니다.',
    'Jäger':
        '사냥꾼',
    'KILLS HEUTE':
        '오늘 킬',
    'Kills heute je Runde (Killer)':
        '오늘 라운드별 킬(킬러)',
    'Kühnheit':
        '대담함',
    'Opferung':
        '희생',
    'PUNKTE':
        '점수',
    'Ping, Punkte, Kills …':
        '핑, 점수, 킬 …',
    'Punkte dieser Runde je Kategorie':
        '이번 라운드 카테고리별 점수',
    'RUNDENZEIT':
        '라운드 시간',
    'Rundenzeit gegen den Schnitt der Map':
        '라운드 시간과 맵 평균 비교',
    'SUCHE HEUTE':
        '오늘 매칭',
    'Schnitt':
        '평균',
    'Suchzeit heute je Runde':
        '오늘 라운드별 매칭 시간',
    'Welche Diagramme':
        '표시할 차트',
    'Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.':
        '라운드가 진행된 시간과 이 맵에서의 내 라운드 평균 시간.',
    'Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.':
        '오늘 각 라운드 전에 로비에서 매칭에 걸린 시간.',
    'Ziel':
        '목표',
    'entk.':
        '탈출',
    'jetzt':
        '현재',
    '{w} von {n}':
        '{n} 중 {w}',
    'Ø {n}':
        '평균 {n}',
    'Ø {t}':
        '평균 {t}',
    # 1.57.74: looks and density of the charts
    'Dichte':
        '밀도',
    'Kartentisch':
        '지도 테이블',
    'Glas':
        '유리',
    'Kompakt (eine Zeile je Diagramm)':
        '컴팩트(차트당 한 줄)',
    'Normal (Diagramm unter dem Titel)':
        '보통(제목 아래 차트)',
    'Aussehen':
        '모양',
    # 1.57.75: views of the system values (sysview)
    'Zeilen (wie bisher)':
        '줄(기존과 동일)',
    'Kurven (FPS, GPU, CPU)':
        '곡선(FPS, GPU, CPU)',
    'Messleisten':
        '미터 막대',
    'Zwei Zeilen (kompakt)':
        '두 줄(컴팩트)',
    'gedrosselt':
        '스로틀링',
    # 1.57.76: the overview follows the game, columns "Betrieb"
    'Aufnahmen öffnen':
        '녹화 열기',
    'Custom Game – Lobby':
        '커스텀 게임 – 로비',
    'Dead by Daylight läuft nicht':
        'Dead by Daylight가 실행 중이 아닙니다',
    'Fenster':
        '창',
    'Map erkannt':
        '맵 인식됨',
    'Platz':
        '공간',
    'Runde beendet':
        '라운드 종료',
    'Spielsprachen':
        '게임 언어',
    'Suche läuft':
        '매칭 중',
    'Wartet auf das Map-Banner':
        '맵 배너 대기 중',
    'heiss':
        '과열',
    'im grünen Bereich':
        '정상',
    'keine Werte ohne Spiel':
        '게임 없이는 값 없음',
    'warm':
        '따뜻함',
    'Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.':
        '라운드, 클립, 스크린샷이 있는 녹화 페이지를 엽니다.',
    'Details':
        '자세히',
    'Verlauf – Runden pro Stunde':
        '추이 – 시간당 라운드',
    'Verlauf – Runden pro Tag':
        '추이 – 일별 라운드',
    'Verlauf – Runden pro Woche':
        '추이 – 주별 라운드',
    'Wann du spielst – Runden nach Wochentag und Uhrzeit':
        '플레이하는 시간 – 요일과 시간대별 라운드',
    '{row} · {column}: {n} Runden':
        '{row} · {column}: {n} 라운드',
    '{when}: {n} Runden':
        '{when}: {n} 라운드',
    'Öffnet die ausführliche Ansicht dazu.':
        '자세한 보기를 엽니다.',
    'Dunkel (Hens)':
        '어두움 (Hens)',
    'Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen „Dunkel“.':
        'hens333.com의 어두운 맵(Lethia, diesermerlin)을 그대로 표시 – 게임에도 적용됩니다. 직접 추가한 이미지와 어두운 버전이 없는 맵은 ‘어두움’을 사용합니다.',
    'Öffnet das Log.':
        '로그를 엽니다.',
    'Navigation ausklappen':
        '탐색 펼치기',
    'Navigation einklappen (nur Symbole)':
        '탐색 접기 (아이콘만)',
    'Zurück zu {page}':
        '{page}(으)로 돌아가기',
    'Öffnet die Seite {page}.':
        '{page} 페이지를 엽니다.',
    'Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.':
        '계산기를 엽니다: 퍽, 아이템, 애드온으로 수리·치료 등의 시간을 계산합니다.',
    'Schliesst die gewählte Map (Esc).':
        '선택한 맵을 닫습니다 (Esc).',
    'Kacheln':
        '타일',
    'Liste':
        '목록',
    'Hell':
        '밝게',
    'Über':
        '정보',
    'Über Fog Scout':
        'Fog Scout 정보',
    'Farbthema „Kartentisch“':
        '색상 테마 ‘지도 테이블’',
    'Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.':
        '독자적인 모습: 짙은 녹색 면, 종이색 글자, 호박색 강조. 위의 색상 칸을 고르면 그 색의 일반 모습으로 돌아갑니다.',
    'Stand der Verbindungen':
        '연결 상태',
    'Einrichten':
        '설정',
    'Map A–Z':
        '맵 A–Z',
    'Grösste zuerst':
        '큰 것부터',
    'Sortierung':
        '정렬',
    'Häufigste Maps – letzte {n} Tage':
        '가장 많이 한 맵 – 최근 {n}일',
    'Kills der letzten Killer-Runden':
        '최근 살인마 라운드의 처치 수',
    'Rollen – letzte {n} Tage':
        '역할 – 최근 {n}일',
    'Wann du spielst – letzte {n} Tage':
        '플레이하는 시간 – 최근 {n}일',
    'ohne Rolle':
        '역할 없음',
    '{when} · {who} · {map}: {n} Kills':
        '{when} · {who} · {map}: 처치 {n}',
    'Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle.':
        '클립을 큰 편집기에서 엽니다. 범위와 위치는 그대로입니다.',
    'Add-on {n}':
        '애드온 {n}',
    'Beispiel laden':
        '예시 불러오기',
    'Einsetzen':
        '넣기',
    'Für alle übernehmen':
        '모두에게 적용',
    'Perk {n}':
        '기술 {n}',
    'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.':
        '이 기술을 제안된 빌드의 첫 번째 빈 자리에 넣습니다.',
    'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.':
        '흔한 경우(생존자 4명이 발전기를 수리, 살인마 1명)로 계산기를 채웁니다. 시험용이며 현재 선택은 사라집니다.',
    'Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt).':
        '이 맵을 시계 방향으로 90° 돌립니다(맵별로 기억).',
    'Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten.':
        '이 맵에 쓸 내 그림을 고릅니다. 기본 그림은 그대로 남습니다.',
    'Öffnet die Statistik.':
        '통계를 엽니다.',
    'Alle zeigen':
        '모두 보기',
    'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.':
        '이 줄의 필터를 모두 되돌립니다. 모든 녹화 또는 클립이 다시 보입니다. 정렬과 보기는 그대로입니다.',
    'Die Kachel davor abspielen.':
        '이전 타일을 재생합니다.',
    'Die nächste Kachel abspielen.':
        '다음 타일을 재생합니다.',
    'Schliesst den Spieler.':
        '플레이어를 닫습니다.',
    'Kein Vorschaubild':
        '미리보기 그림 없음',
    'Bild wird erstellt …':
        '그림을 만드는 중 …',
    'Vorschaubild folgt nach der Runde':
        '미리보기 그림은 라운드 후에 만들어집니다',
    'Einrichtung fortsetzen':
        '설정 계속하기',
    'Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast.':
        '설정 도우미로 돌아가 떠났던 단계부터 계속합니다.',
    'Zum vorherigen / nächsten Schnitt':
        '이전 / 다음 컷으로',
    'Klicken klappt diesen Abschnitt ein oder aus.':
        '클릭하여 이 섹션을 접거나 펼칩니다.',
    'Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 oder -2 (relativ). Esc bricht ab.':
        '클릭하고 시간을 입력하면 Enter로 이동합니다 – 예: 1:23.5, 83, +5 또는 -2(상대). Esc는 취소.',
    '„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.':
        '“{text}”은(는) 시간이 아닙니다 – 예: 1:23.5, 83 또는 +5.',
    # 1.57.111
    "Timer":
        "타이머",
    "TIMER":
        "타이머",
    "Timer {n}":
        "타이머 {n}",
    "Countdowns per Hotkey":
        "단축키로 카운트다운",
    "Dunkle Fläche hinter den Timern":
        "타이머 뒤 어두운 배경",
    "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.":
        "타이머 뒤에 모서리가 둥근 반투명 어두운 배경을 표시합니다.",
    "Eigener Timer":
        "사용자 타이머",
    "Sekunden":
        "초",
    "Timer 1 starten":
        "타이머 1 시작",
    "Timer 2 starten":
        "타이머 2 시작",
    "Timer 3 starten":
        "타이머 3 시작",
    "Timer 4 starten":
        "타이머 4 시작",
    "Timer zurücksetzen":
        "타이머 초기화",
    "Ton, wenn ein Timer abgelaufen ist":
        "타이머가 끝나면 소리 내기",
    "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.":
        "타이머가 0:00이 되면 바로 Windows 알림음을 재생합니다. 이 PC에서만 재생되며 게임에는 아무것도 보내지 않습니다.",
    "UNHOOK":
        "언훅",
    "Unhook-Schutz (alle Survivor)":
        "언훅 보호 (모든 생존자)",
    "Chase starten/stoppen":
        "체이스 시작/정지",
    "Chase zurücksetzen":
        "체이스 초기화",
    "Chase: andere Seite":
        "체이스: 상대 쪽",
    "GEGNER":
        "상대",
    "ICH":
        "나",
    "{n} Chases · längste {time}":
        "체이스 {n}회 · 최장 {time}",
    "Ø Chase":
        "평균 체이스",
    "Beste Serie mit einem Killer":
        "한 킬러 최고 연승",
    "Letzte Runde ({map}) als Niederlage gezählt.":
        "지난 판({map})을 패배로 기록했습니다.",
    "Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.":
        "지난 판({map})에 기록했습니다. 단, 파밍 라운드와 사용자 지정 게임은 연승에 포함되지 않습니다.",
    "Letzte Runde ({map}) als Sieg gezählt.":
        "지난 판({map})을 승리로 기록했습니다.",
    "Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende.":
        "아직 저장된 판이 없습니다. 승패는 판이 끝난 뒤에 기록됩니다.",
    "Runde gewonnen":
        "판 승리",
    "Runde verloren":
        "판 패배",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "이 킬러 또는 생존자로서의 연승 (3킬부터 승리)",
    "Sieg-Serie (Killer)":
        "연승 (킬러)",
    "Sieg-Serie {n}":
        "연승 {n}",
    "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.":
        "타이머 아래에 이번 판 킬러 또는 생존자로서의 현재 연승과 기록을 표시합니다. 통계 페이지 데이터에서, 아직 없으면 단축키 \"판 승리/패배\"에서 가져옵니다.",
    "{n} × SIEG":
        "{n} × 승리",
    "{who}: Serie {n} · Rekord {best}":
        "{who}: 연승 {n} · 기록 {best}",
    "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen.":
        "이름은 OBS와 정확히 같아야 합니다. 이 두 장면 사이에서만 전환하며, OBS가 다른 장면(예: 휴식 장면)을 보여 주고 있으면 그대로 둡니다. 녹화를 켜지 않아도 됩니다.",
    "OBS-Szene mit dem Spiel wechseln":
        "게임에 맞춰 OBS 장면 전환",
    "OBS-Szene nicht gewechselt: {error}":
        "OBS 장면을 전환하지 못했습니다: {error}",
    "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen den beiden Szenen, die du hier nennst.":
        "매치가 시작되면 OBS를 매치 장면으로, 끝나면 로비 장면으로 되돌립니다. 여기에 적은 두 장면 사이에서만 전환합니다.",
    "Szene Lobby/Menü":
        "로비/메뉴 장면",
    "Szene im Match":
        "매치 중 장면",
    "Gewürfelt – {text}":
        "뽑기 결과 – {text}",
    "Killer würfeln":
        "킬러 뽑기",
    "Killer-Perks":
        "킬러 퍽",
    "Killer-Perks würfeln":
        "킬러 퍽 뽑기",
    "Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.":
        "킬러 한 바퀴: {total}명 중 {n}명 남음 – 모두 한 번씩 나오면 다시 시작합니다.",
    "Noch nichts gewürfelt.":
        "아직 뽑지 않았습니다.",
    "Survivor-Perks":
        "생존자 퍽",
    "Survivor-Perks würfeln":
        "생존자 퍽 뽑기",
    "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im Spiel wird nichts gewählt.":
        "킬러를 무작위로 고릅니다. 모두 한 번씩 나오기 전에는 중복되지 않습니다. 표시만 하며 게임에서는 아무것도 선택하지 않습니다.",
    "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.":
        "게임의 모든 퍽에서 킬러 퍽 네 개를 무작위로 고릅니다.",
    "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.":
        "게임의 모든 퍽에서 생존자 퍽 네 개를 무작위로 고릅니다.",
    "Würfeln":
        "뽑기",
    "HAKEN":
        "갈고리",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "카드에 생존자의 갈고리 단계 표시(살인마일 때)",
    "Unhook-Timer beim Abhängen automatisch starten":
        "구출되면 구출 타이머 자동 시작",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "쓰러지면 추격 시계 자동 정지",
    "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse.":
        "이를 위해 Fog Scout는 경기 중 화면 왼쪽의 DBD 생존자 목록을 읽습니다. 그 목록의 화면 픽셀(아이콘과 세로선, 이름은 읽지 않음)만 읽으며 게임 자체에서는 아무것도 읽지 않습니다. 같은 결과가 두 번 이어지면 변화로 칩니다(약 1초 뒤). DBD의 기본 HUD 크기에서 동작합니다.",
    "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen in DBDs Survivor-Liste.":
        "살인마일 때 각 생존자의 갈고리 단계(0, 1, 2; x = 사망)를 한 줄로 표시합니다. DBD 생존자 목록의 세로선에서 읽습니다.",
    "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs Survivor-Liste, etwa eine Sekunde später.":
        "생존자가 갈고리에서 구출되면 ‘구출 보호’로 설정한 모든 타이머 칸을 시작합니다. DBD 생존자 목록으로 인식하며 약 1초 뒤에 반응합니다.",
    "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der Hotkey „Chase starten/stoppen“.":
        "DBD 생존자 목록에서 생존자가 쓰러지면 실행 중인 1v1 추격 시계를 멈춥니다. 단축키 ‘추격 시작/정지’와 같습니다.",
    "1v1":
        "1v1",
    "Chase-Uhr mit Spielstand":
        "점수가 있는 추격 시계",
    "Oben in der Mitte":
        "위쪽 가운데",
    "SCORE":
        "점수",
    "Namen":
        "이름",
    "1v1-Anzeigetafel im Spiel zeigen":
        "게임에 1v1 점수판 표시",
    "Anzeigetafel":
        "점수판",
    "Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein.":
        "꺼짐 – 위의 스위치(또는 오버레이 목록의 '1v1')로 추격 시계를 켭니다.",
    "Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel":
        "1v1용 추격 시계 – 시간, 점수, 게임 안의 점수판",
    "Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.":
        "비워 두면 '나'와 '상대'. 이름은 최대 12자.",
    "Namen, Spielstand, Hotkeys und das automatische Stoppen stehen auf der Seite „1v1“ links in der Navigation.":
        "이름, 점수, 단축키, 자동 정지는 왼쪽 내비게이션의 '1v1' 페이지에 있습니다.",
    "Platz und Grösse im Overlay …":
        "오버레이에서의 위치와 크기 …",
    "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.":
        "게임 화면 위쪽에 1v1 점수판을 표시하고 추격 시계와 단축키를 켭니다.",
    "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.":
        "오버레이 페이지를 열고 '1v1' 요소를 고릅니다. 위치, 크기, 불투명도가 거기 있습니다.",
    "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.":
        "표시된 쪽의 추격을 시작하거나 멈춥니다. 단축키와 같습니다.",
    "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.":
        "시계를 다른 쪽에 넘깁니다. 진행 중인 추격은 먼저 멈춥니다.",
    "Setzt beide Zeiten und den Spielstand auf null.":
        "두 시간과 점수를 0으로 되돌립니다.",
    "Timer im Spiel":
        "게임 속 타이머",
    "1v1-Anzeigetafel":
        "1v1 점수판",
    "Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten":
        "구출 보호와 퍽 카운트다운 – 시작, 초기화, 키",
    "Countdowns":
        "카운트다운",
    "Timer-Karte im Spiel zeigen":
        "게임에 타이머 카드 표시",
    "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein.":
        "꺼짐 – 위의 스위치(또는 오버레이 목록의 '타이머')로 타이머를 켭니다.",
    "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.":
        "게임에 타이머 카드를 표시하고 타이머 단축키를 켭니다.",
    "Startet diesen Timer (neu) – wie sein Hotkey.":
        "이 타이머를 (다시) 시작합니다. 단축키와 같습니다.",
    "Setzt alle Timer zurück – wie der Hotkey.":
        "모든 타이머를 초기화합니다. 단축키와 같습니다.",
    "Automatik":
        "자동",
    "Erkennung und Aufnahme":
        "인식과 녹화",
    "Im Spiel sichtbar":
        "게임에서 보임",
    "Was jeder Timer zählt, die Tasten, der Ton und das automatische Starten stehen auf der Seite „Timer“ links in der Navigation.":
        "각 타이머가 무엇을 세는지, 키, 소리, 자동 시작은 왼쪽 내비게이션의 '타이머' 페이지에 있습니다.",
    "Platz und Aussehen im Overlay …":
        "오버레이에서의 위치와 모양 …",
    "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.":
        "오버레이 페이지를 열고 '타이머' 요소를 고릅니다. 카드의 위치, 크기, 불투명도, 모양이 거기 있습니다.",
    "WIN":
        "승",
    "LOSE":
        "패",
    "W":
        "승",
    "L":
        "패",
    "Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30":
        "라운드가 아직 동기화되지 않음 – 페이지는 최근 30개만 보여 줍니다",
    "Abgleichen …":
        "동기화 …",
    "Abgleichen":
        "동기화",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "많은 라운드가 아직 통계 페이지와 동기화되지 않았으면 알림",
    "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden dazugekommen sind. Nur mit eingerichteten Match-Daten.":
        "통계 페이지는 최근 30개 매치만 보여 줍니다 – 더 오래된 것은 나중에 영영 사라집니다. DBD를 닫고 약 15초 뒤, 마지막 동기화 이후 20라운드 이상 늘었으면 Fog Scout가 한 번 알려 줍니다. 매치 데이터를 설정한 경우에만.",
    "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich nie – dann erst nach dem Spiel.":
        "브라우저에서 통계 페이지를 엽니다. 유저스크립트가 매치를 저장합니다. DBD가 실행 중일 때는 절대 열리지 않고 게임이 끝난 뒤에만 열립니다.",
    "{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite öffnen (Übersicht → „Abgleichen …“).":
        "마지막 동기화 이후 {n}라운드가 아직 여기에 없습니다 – 게임이 끝난 뒤 통계 페이지를 여세요(개요 → '동기화 …').",
    "{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht „Abgleichen …“ klicken, damit das Userscript sie speichert.":
        "통계 페이지에 아직 {n}라운드가 없습니다 – 최근 30개만 보여 줍니다. 개요에서 '동기화 …'를 누르면 유저스크립트가 저장합니다.",
    "Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet wird“ einschalten.":
        "Dead by Daylight가 실행 중일 때는 통계 페이지가 절대 열리지 않습니다. 게임이 끝난 뒤 '동기화 …'를 다시 누르거나 설정 → 매치 데이터에서 'DBD를 닫으면 통계 페이지 열기'를 켜세요.",
    "Ergebnis von Hand:":
        "직접 입력한 결과:",
    "Gewonnen":
        "승리",
    "Verloren":
        "패배",
    "Als gewonnen zählen":
        "승리로 집계",
    "Als verloren zählen":
        "패배로 집계",
    "{n} Runden als gewonnen gezählt.":
        "{n}라운드를 승리로 집계했습니다.",
    "{n} Runden als verloren gezählt.":
        "{n}라운드를 패배로 집계했습니다.",
    "{n} Runden ohne eigenes Ergebnis.":
        "{n}라운드에서 직접 입력한 결과를 지웠습니다.",
    "Sieg (von Hand)":
        "승리(직접)",
    "Niederlage (von Hand)":
        "패배(직접)",
    "{result} (laut Liste)":
        "{result}(목록 기준)",
    "Als Farming-Gegner":
        "파밍 상대로 지정",
    "Nicht mehr Farming-Gegner":
        "파밍 상대에서 제외",
    "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "통계 페이지에 결과가 없는 동안 표시한 라운드를 승리로 집계합니다(연승과 '오늘'). 다시 누르면 취소됩니다.",
    "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "통계 페이지에 결과가 없는 동안 표시한 라운드를 패배로 집계합니다(연승과 '오늘'). 다시 누르면 취소됩니다.",
    "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.":
        "표시한 라운드의 녹화를 기본 동영상 플레이어로 재생합니다.",
    "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.":
        "이 클립이 나온 라운드의 녹화를 '라운드' 탭에 보여 줍니다.",
    "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die Aufnahmen bleiben, wo sie sind.":
        "표시한 캐릭터와의 모든 라운드를 파밍 라운드로 집계합니다(예전 라운드 포함). 녹화는 그대로 둡니다.",
    "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen wieder normal, ausser sie sind aus einem anderen Grund Farming.":
        "표시한 캐릭터는 더 이상 파밍 상대가 아닙니다. 다른 이유로 파밍이 아니라면 그 라운드는 다시 일반으로 집계됩니다.",
    "Schon ausprobiert?":
        "써 보셨나요?",
    "Ansehen":
        "보기",
    "Keine Tipps mehr":
        "팁 그만 보기",
    "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.":
        "이 기능을 켜고 설정하는 곳을 엽니다.",
    "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.":
        "이 기능은 더 이상 소개하지 않습니다 – 다음 기능이 나옵니다.",
    "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.":
        "'써 보셨나요?' 카드는 더 이상 나오지 않습니다. 모든 기능은 그대로 있습니다.",
    "Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, ohne dass Fog Scout eine Taste drückt.":
        "다른 생존자의 퍽, 아이템, 애드온을 HUD의 각 줄 옆에 보여 줍니다. 일시 정지 메뉴에서 읽으며 Fog Scout가 키를 누르지 않습니다.",
    "Timer und Haken-Stufen":
        "타이머와 갈고리 단계",
    "Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst und als Killer stehen die Haken-Stufen jedes Survivors darunter.":
        "Decisive Strike, Borrowed Time 등을 위한 4개의 카운트다운. 원하면 구출 타이머가 저절로 시작되고, 살인마일 때는 각 생존자의 갈고리 단계가 아래에 표시됩니다.",
    "Jede Runde aufnehmen":
        "모든 라운드 녹화",
    "Diagramme im Spiel":
        "게임 속 차트",
    "Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt.":
        "축구 같은 체이스 시계: 내 시간과 상대의 시간을 키로 시작하고 전환합니다.",
    "Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips.":
        "지금 누르고 있는 키, 마우스 버튼, 게임패드 버튼을 보여 줍니다. 녹화와 클립에도 쓸 수 있습니다.",
    "Notizen je Map und Killer":
        "맵과 살인마별 메모",
    "Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map erkannt ist.":
        "맵이나 살인마에 대한 몇 줄의 메모. 맵이 인식되면 게임 속 지도 아래에 표시됩니다.",
    "Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus.":
        "Ctrl+F로 페이지, 설정, 맵, 최근 라운드를 찾고 명령을 바로 실행합니다.",
    "Map {share} ({right} von {n})":
        "맵 {share} ({n}개 중 {right})",
    "Rolle {share} ({right} von {n})":
        "역할 {share} ({n}개 중 {right})",
    "Killer {share} ({right} von {n})":
        "살인마 {share} ({n}개 중 {right})",
    "Richtig erkannt laut Seite: {list}":
        "페이지 기준 올바르게 인식: {list}",
    "Rundenergebnis aus der Survivor-Liste mitschreiben":
        "생존자 목록에서 라운드 결과 기록",
    "alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die Stats-Seite es liefert":
        "2초마다 왼쪽 목록을 봅니다. 통계 페이지의 결과가 올 때까지 '최근 라운드'에 결과를 표시합니다",
    "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der Liste, nie Namen.":
        "라운드가 끝나면 Fog Scout가 왼쪽 목록을 보고 어떤 생존자가 죽었거나 탈출했는지 기억하고, 통계 페이지의 결과가 올 때까지 그 라운드의 결과('목록 기준')를 '최근 라운드'와 연속 기록에 표시합니다. 통계 페이지가 항상 우선합니다. '진단 복사'에서 둘을 비교합니다. 목록의 픽셀만 읽고 이름은 절대 읽지 않습니다.",
    "Haken":
        "갈고리",
    "abgehängt":
        "구출",
    "am Boden":
        "쓰러짐",
    "Treffer":
        "피격",
    "tot/entkommen":
        "사망/탈출",
    "Chase-Ende":
        "체이스 종료",
    "Spielereignis":
        "게임 이벤트",
    "N / Shift+N":
        "N / Shift+N",
    "Zum nächsten / vorigen Spielereignis (Haken, Down …)":
        "다음 / 이전 게임 이벤트로(갈고리, 쓰러짐 …)",
    "Alle Spielereignisse":
        "모든 게임 이벤트",
    "Welche Spielereignisse die Zeitleiste zeigt und N / Shift+N anspringen.":
        "타임라인에 표시하고 N / Shift+N으로 이동할 게임 이벤트.",
    "Beste Serie":
        "최고 연승",
    "Aktuelle Serie":
        "현재 연승",
    "Anzeigen auf":
        "표시 위치",
    "Beim Spiel":
        "게임과 같은 화면",
    "Bildschirm 1":
        "화면 1",
    "Bildschirm 2":
        "화면 2",
    "Bildschirm 3":
        "화면 3",
    "Bildschirm 4":
        "화면 4",
    "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel.":
        "화면: 맵을 타이머와 줄과 함께 게임 안이 아니라 다른 화면에 크게 표시합니다(왼쪽부터 셉니다. DBD가 그 화면에서 실행 중이거나 화면이 없으면 맵은 게임 쪽에 남습니다). 별도 창: 모든 요소가 옮기고 크기를 바꿀 수 있는 일반 창에 표시되며, 이때 게임 안에는 아무것도 나타나지 않습니다. 창을 닫으면 오버레이는 다시 게임 쪽에 표시됩니다.",
    "Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel.":
        "오버레이를 별도 창에 표시: 맵과 모든 요소가 이제 게임이 아니라 그 창에 표시됩니다.",
    "Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel.":
        "별도 오버레이 창을 닫았습니다. 오버레이는 다시 게임 쪽에 표시됩니다.",
    "Eigenes Fenster (alle Elemente)":
        "별도 창(모든 요소)",
    'Für 1920×1080 (Full HD)':
        '1920×1080(Full HD)용',
    'Für 2560×1440 (2K)':
        '2560×1440(2K)용',
    'Für 3440×1440 (Ultrawide)':
        '3440×1440(울트라와이드)용',
    'Für 3840×2160 (4K)':
        '3840×2160(4K)용',
    'Neue Auflösung: passende Vorlage nehmen':
        '새 해상도: 맞는 프리셋 사용',
    'Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete Grösse wird nie überschrieben.':
        'DBD가 처음으로 다른 종류의 창(울트라와이드 대신 16:9, 1080p, 2K, 4K)에서 실행되면, 그 크기는 이전 크기의 레이아웃 대신 맞는 프리셋 “…용”으로 시작합니다. 이미 설정한 크기는 절대 덮어쓰지 않습니다.',
    'DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.':
        'DBD 창 {size}: 이 해상도의 프리셋 “{name}”을(를) 적용했습니다.',
    'Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon erledigt ist.':
        '이 연결을 단계별로 안내하고 이미 완료된 항목을 보여 주는 창을 엽니다.',
    'Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.':
        'Spotify 대시보드의 “Redirect URIs”에 넣어야 하는 주소를 복사합니다.',
    'Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den Einstellungen – dort steht alles, was sie kann.':
        '이 창을 닫고 설정에서 이 연결의 상자로 이동합니다. 할 수 있는 모든 것이 그곳에 있습니다.',
    '{name} verbinden':
        '{name} 연결',
    'Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, während du im Browser bist.':
        '단계별로 진행합니다. 완료된 항목은 오른쪽에 표시됩니다. 브라우저에서 작업하는 동안 이 창을 열어 둘 수 있습니다.',
    'erledigt':
        '완료',
    'offen':
        '미완료',
    'Redirect-URI kopieren':
        'Redirect URI 복사',
    'Redirect-URI kopiert.':
        'Redirect URI를 복사했습니다.',
    'Alle Einstellungen zeigen':
        '모든 설정 보기',
    'Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei „Redirect URIs“ genau die Adresse unten eintragen.':
        '개발자 대시보드에서 “Create app”을 선택합니다. 이름은 자유, API는 “Web API”, “Redirect URIs”에는 아래 주소를 정확히 입력합니다.',
    'Die „Client ID“ der App kopieren und hier einfügen.':
        '앱의 “Client ID”를 복사해 여기에 붙여 넣습니다.',
    'Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe.':
        'Spotify에 연결합니다. 브라우저가 한 번 허용을 묻습니다.',
    'Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt.':
        '켜면 음악 카드에 다음 곡이 표시됩니다.',
    'In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.':
        'Google Cloud Console에서 프로젝트를 만들고 “YouTube Data API v3”를 사용 설정합니다.',
    'Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei herunterladen und hier laden.':
        '“사용자 인증 정보”에서 유형이 “데스크톱 앱”인 OAuth 클라이언트를 만들고 JSON 파일을 내려받아 여기에서 불러옵니다.',
    'Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab.':
        '“대상”에서 앱을 게시합니다. 그렇지 않으면 로그인이 7일마다 만료됩니다.',
    'Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe.':
        'YouTube에 연결합니다. 브라우저가 한 번 허용을 묻습니다.',
    'Einschalten: neue Clips werden dann von selbst hochgeladen.':
        '켜면 새 클립이 자동으로 업로드됩니다.',
    'In der {ki_site} einen API-Key anlegen und kopieren.':
        '{ki_site}에서 API 키를 만들고 복사합니다.',
    'Den Key hier einfügen und prüfen.':
        '키를 여기에 붙여 넣고 확인합니다.',
    'Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen darf – jedes Häkchen ist eine eigene Stelle.':
        '아래의 “모든 설정 보기”를 누르고 “{ki}” 상자에서 {ki}가 도와도 되는 곳에 체크합니다. 체크마다 별도의 위치입니다.',
    '{done} von {total} Schritten erledigt':
        '{total}단계 중 {done}단계 완료',
    'Alle Schritte erledigt.':
        '모든 단계를 완료했습니다.',
    'Unter dem Namen der neuen Datei steht eine Verknüpfung.':
        '새 파일 이름 위치에 링크가 있습니다.',
    'die Datei ist nicht mehr die, die eingereiht wurde':
        '대기열에 추가된 파일이 아닙니다',
    'der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen':
        '클립이 잘리지 않았을 수 있습니다 – 확인한 뒤 직접 다시 대기열에 추가하세요',
    'die Datei ist inzwischen eine andere':
        '그사이 다른 파일로 바뀌었습니다',
    'die Datei liegt nicht im Aufnahmeordner':
        '파일이 녹화 폴더 안에 없습니다',
    'OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende':
        'OBS가 지금 다른 것을 녹화 중입니다 – 건드리지 않았습니다. 자체 녹화는 이미 끝났습니다',
    'Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. Später noch einmal versuchen.':
        '기록이 현재 잠겨 있습니다 – (완전히) 삭제되지 않았습니다. 나중에 다시 시도하세요.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden.':
        '{folder}/에 사본을 만들 수 없습니다.',
    'Die Einstellungen konnten nicht gespeichert werden – nichts geändert.':
        '설정을 저장할 수 없습니다 – 변경된 내용이 없습니다.',
    'Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.':
        '녹화 색인이 지금 잠겨 있습니다 – {file}은(는) 가능해지는 대로 등록됩니다.',
    'Mehr als {n} Untertitel gehen nicht.':
        '자막은 {n}개까지만 가능합니다.',
    'Der gelesene Text ist zu lang.':
        '읽은 텍스트가 너무 깁니다.',
    'Diese Map hat schon {n} eigene Zuordnungen.':
        '이 맵에는 이미 직접 지정한 항목이 {n}개 있습니다.',
    'Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden nicht aufgenommen.':
        '녹화 드라이브를 읽을 수 없습니다 – 드라이브를 다시 연결하세요. 그때까지 게임이 녹화되지 않습니다.',
    'Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen.':
        '녹화 드라이브가 거의 찼습니다 – 게임이 녹화되지 않습니다.',
    '{n} Runden in Folge wurden nicht aufgenommen: {why}':
        '{n}게임 연속으로 녹화되지 않았습니다: {why}',
    'Die Runde wurde nicht aufgenommen: {why}':
        '게임이 녹화되지 않았습니다: {why}',
    'Aufnahme-Laufwerk nicht lesbar':
        '녹화 드라이브를 읽을 수 없음',
    'Aufnahme-Laufwerk fast voll':
        '녹화 드라이브가 거의 참',
    'OBS hat die Aufnahme nicht gestartet':
        'OBS가 녹화를 시작하지 않음',
    'OBS hat die Aufnahme vor dem Rundenende beendet':
        'OBS가 게임이 끝나기 전에 녹화를 종료함',
    'OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles.':
        'OBS가 더 이상 녹화하지 않습니다 – 이 게임의 나머지 또는 전체가 없습니다.',
    'Aufnahme-Laufwerk nicht lesbar – nichts gestartet':
        '녹화 드라이브를 읽을 수 없음 – 아무것도 시작하지 않음',
    'Runde nicht aufgenommen':
        '게임이 녹화되지 않음',
    'Platte nicht lesbar':
        '드라이브를 읽을 수 없음',
    '{n} Runden fehlen':
        '{n}게임 없음',
    'letzte Runde fehlt':
        '마지막 게임 없음',
    '{n} nicht aufgenommen':
        '{n}개 녹화 안 됨',
    'Du':
        '나',
    'Erster Treffer':
        '첫 피격',
    'Erster Down':
        '첫 쓰러짐',
    'Erster Haken':
        '첫 갈고리',
    '{n} erkannt':
        '{n}회 인식',
    'Chase-Uhr':
        '추격 타이머',
    'Rundenbericht':
        '라운드 보고서',
    'Von dieser Runde sind nur die Punkte bekannt.':
        '이 라운드는 점수만 기록되어 있습니다.',
    '‹ Ältere Runde':
        '‹ 이전 라운드',
    'Neuere Runde ›':
        '다음 라운드 ›',
    'In dieser Auswahl ist keine Runde mit Verlauf.':
        '이 선택에는 타임라인이 있는 라운드가 없습니다.',
    'Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.':
        '타임라인을 클릭하거나 행을 두 번 클릭하면 녹화의 해당 장면으로 이동합니다.',
    'Zeit':
        '시간',
    'Ereignis':
        '이벤트',
    'Wer':
        '누구',
    'Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung.':
        '녹화에서 이 순간을 찾을 수 없어 이동 없이 엽니다.',
    'Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr Punkte.':
        'Fog Scout는 라운드 중에 생존자 목록에서 이벤트를, 오른쪽 위 메시지에서 점수를 읽습니다. 인식하지 못한 것은 여기에 없으며, 녹화 중이 아니면 시간은 약 2초 정도의 오차가 있습니다. 파밍 라운드와 1.57.145 이전 버전의 라운드에는 타임라인이 없습니다. 빨간 막대는 갈고리에 걸린 시간, 선이 높을수록 점수가 많음을 뜻합니다.',
    'Verlauf der Runde':
        '라운드 진행',
    'Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein Klick springt in die Aufnahme.':
        '라운드를 타임라인으로 보여 줍니다: 피격, 쓰러짐, 갈고리, 구출, 점수. 클릭하면 녹화의 해당 장면으로 이동합니다.',
    'Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.':
        '선택한 라운드 중 타임라인이 있는 이전 라운드를 표시합니다.',
    'Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.':
        '선택한 라운드 중 타임라인이 있는 다음 라운드를 표시합니다.',
    'Zeitfenster':
        '시간 범위',
    'Suche läuft …':
        '검색 중 …',
    'Szenen: {n} · Aufnahmen: {k}':
        '장면: {n} · 녹화: {k}',
    '{n} durchsucht':
        '{n}개 검색함',
    'mindestens {n}×':
        '최소 {n}회',
    'innerhalb {n} s':
        '{n}초 이내',
    'Szene ansehen':
        '장면 보기',
    'Stelle':
        '위치',
    'Szene':
        '장면',
    'Suche fehlgeschlagen – Details in fogscout.log':
        '검색 실패 – 자세한 내용은 fogscout.log',
    '{n}× {what} in {s} s':
        '{s}초 동안 {what} {n}회',
    'die neuesten {n} gezeigt':
        '최신 {n}개 표시',
    '{n} ohne Ereignisse':
        '이벤트 없음 {n}개',
    'Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 haben keine Ereignisse. Die Suche erstellt keine Clips.':
        '녹화 중에 Fog Scout가 생존자 목록에서 읽은 이벤트를 검색합니다. 그때 인식하지 못한 것은 찾을 수 없습니다. 모든 생존자를 합쳐서 셉니다. 1.57.135 이전 버전의 녹화에는 이벤트가 없습니다. 검색은 클립을 만들지 않습니다.',
    'Szenen':
        '장면',
    'Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.':
        '선택한 장면 몇 초 전부터 녹화를 엽니다.',
    'Im Video zeigen:':
        '영상에 표시:',
    'Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.':
        '끔: 이 요소는 게임에서만 보이고 녹화에는 나오지 않습니다. 녹화 중에도 바로 적용됩니다. 지도 안에 그려진 정보는 지도에 포함됩니다.',
    'In dieser Auswahl ist keine Killer-Runde mit Verlauf.':
        '이 선택에는 타임라인이 있는 살인마 라운드가 없습니다.',
    'Deine letzten {n} Runden (davor): {times}':
        '최근 {n}라운드(이전): {times}',
    'Median, {n} Runden · meist {low}–{high}':
        '중앙값, {n}라운드 · 대부분 {low}–{high}',
    'Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.':
        '{n}라운드 미만인 살인마와 지도는 표에 없습니다.',
    'Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version 1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die fragliche Zeit nicht mit.':
        '지도 배너부터의 시간이며, 타임라인이 있는 일반 살인마 라운드만 포함합니다(버전 1.57.145부터). 중앙값은 라운드의 절반이 더 빨랐고 나머지 절반이 더 느렸다는 뜻으로, 유난히 긴 라운드에 왜곡되지 않습니다. Fog Scout가 라운드에서 무언가를 놓쳤다면(쓰러짐 없이 갈고리) 의심스러운 시간은 세지 않습니다.',
    'Aus der YouTube-Warteschlange nehmen':
        'YouTube 대기열에서 제거',
    'YouTube: aus der Warteschlange genommen – {file}':
        'YouTube: 대기열에서 제거함 – {file}',
    'Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die Dateien in einen normalen Ordner an dieser Stelle legen.':
        '데이터 폴더 {folder}은(는) 다른 폴더로 연결되는 링크입니다. Fog Scout는 관리자 권한으로 실행되므로 그 폴더에 쓰지 않습니다.\n\n링크를 제거하고 같은 위치에 일반 폴더를 만들어 파일을 넣어 주세요.',
    'Die alte Autostart-Aufgabe entfernt nur das Setup oder ein Administrator.':
        '이전 자동 시작 작업은 설치 프로그램이나 관리자만 제거할 수 있습니다.',
    'Festlegen, in welchen Regionen DBD Matches sucht':
        'DBD가 매치를 찾을 지역 선택',
    'Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.':
        '서버 페이지로: DBD가 매치를 찾을 지역을 정합니다.',
    'PC und Server':
        'PC와 서버',
    'Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den Spielserver nicht mehr.':
        '지역과 핑은 이전 라운드의 값입니다. 1.57.196 버전부터 Fog Scout는 게임 서버를 측정하지 않습니다.',
    'Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte.':
        '바로 가기를 만들었습니다. Fog Scout는 관리자 권한 없이 시작됩니다.',
    'alle erlaubt':
        '모두 허용',
    '{free} von {total} erlaubt':
        '{total}개 중 {free}개 허용',
    'Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl.':
        '이 선택에는 핑이나 끊김 기록과 통계 페이지 결과가 있는 라운드가 없습니다.',
    'Installiert wird nie, solange DBD läuft. „Automatisch“ startet das nicht signierte Setup von selbst – nur Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus demselben Release: Sie erkennt beschädigte Downloads, kein übernommenes Projekt.':
        'DBD가 실행 중일 때는 설치하지 않습니다. “자동으로 설치”는 서명되지 않은 설치 프로그램을 스스로 시작하며, 관리자 권한만 Windows가 묻습니다. 체크섬(SHA-256)은 같은 릴리스에서 가져오므로 손상된 다운로드는 찾아내지만 탈취된 프로젝트는 찾아내지 못합니다.',
    'Startet das Programm bei der Anmeldung im Infobereich.':
        '로그인할 때 알림 영역에서 프로그램을 시작합니다.',
    'Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.':
        'DBD가 시작될 때 OBS에 연결할 수 없으면 프로그램이 OBS를 한 번 알림 영역으로 최소화해 시작합니다 – 열린 OBS 창이 없을 때만. DBD를 닫아도 OBS는 열려 있습니다.',
    'Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. Ergebnis laut Stats-Seite.':
        '핑 = 라운드 중 서버 지역까지의 중앙값, 끊김 = 게임 서버에서 받는 데이터의 공백 – 둘 다 1.57.195 버전까지의 라운드에만 있습니다. 결과는 통계 페이지 기준.',
    'Höchstens {n} auf einmal. Die Werte kommen aus dem, was Fog Scout ohnehin misst (Systemwerte, deine Runden und Match-Daten, Punkte, Bloodpoints) – nichts Neues aus dem Spiel, nichts wird gesendet. Zu sehen, solange die Karte zu sehen ist; FPS nur mit HWiNFO.':
        '한 번에 최대 {n}개. 값은 Fog Scout가 원래 측정하는 것(시스템 값, 내 라운드와 매치 데이터, 점수, 블러드포인트)에서 옵니다 – 게임에서 새로 읽는 것은 없고 아무것도 보내지 않습니다. 맵이 보이는 동안 표시되며, FPS는 HWiNFO가 있을 때만.',
    'Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …':
        '검은 띠에 최대 6개의 작은 차트: 점수, 오늘의 킬, 최근 10라운드, FPS …',
    '{k} als Killer · {s} als Survivor': '살인마 {k} · 생존자 {s}',
    '{n} Runden · {four}× 4K': '{n}라운드 · {four}× 4K',
    'noch kein Ergebnis': '아직 결과 없음',
    'Killer auf dieser Map': '이 맵의 살인마',
    'Noch keine Runde auf dieser Map gespielt.': '이 맵에서 아직 플레이한 라운드가 없습니다.',
    'zuletzt am {date}': '마지막 {date}',
    'Carbon – am genauesten, fast dreimal so teuer wie Helium':
        'Carbon – 가장 정확함, Helium의 거의 세 배 가격',
    'Helium – empfohlen':
        'Helium – 추천',
    'Flash-Lite – am günstigsten':
        'Flash-Lite – 가장 저렴',
    '{ki}: Das sieht nicht wie ein API-Key aus.':
        '{ki}: API 키처럼 보이지 않습니다.',
    'Abrechnung ist aktiv, ich bin 18 oder älter':
        '결제가 활성화되어 있고 만 18세 이상입니다',
    'Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        '유료 API 키 전용입니다. 키는 결제가 활성화된 Google 프로젝트의 것이어야 하며, 만 18세 이상이어야 합니다. 결제가 활성화되어 있는지는 Fog Scout가 확인할 수 없습니다. 이 상자에서 체크한 내용은 {company}({host})로 전송됩니다: 질문과 요청, 숫자로 된 편집 정보와 통계 값, 그리고 이미지를 허용한 곳에서는 플레이어 이름이 보일 수 있는 이미지입니다. 클릭할 때만, 본인의 API 키로, 본인 비용으로 전송됩니다.',
    # FSC-0016: the choice of the AI service
    'Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.':
        'Gemini는 유료 API 키(결제가 활성화된 Google 프로젝트)로만, 만 18세 이상만 사용할 수 있습니다.',
    'KI-Dienst':
        'AI 서비스',
    'Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine Kosten.':
        '이 상자의 모든 기능에 적용됩니다. 서비스마다 API 키, 모델, 비용이 따로 있습니다.',
    '{name} benutzen?':
        '{name} 사용할까요?',
    'Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        '이 상자에서 체크한 내용은 {company}({host})로 전송됩니다: 질문과 요청, 숫자로 된 편집 정보와 통계 값, 그리고 이미지를 허용한 곳에서는 플레이어 이름이 보일 수 있는 이미지입니다. 클릭할 때만, 본인의 API 키로, 본인 비용으로 전송됩니다.',
    'Einverstanden':
        '동의',
    'Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, bis du ihn dort widerrufst.':
        '저장된 {ki} API 키를 삭제할까요? 제공업체에서 취소할 때까지 그곳에서는 계속 유효합니다.',
    '{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen.':
        '{ki}: 가격이 같거나 더 저렴한 모델을 사용할 수 없습니다 – 더 비싼 모델을 쓰지 않도록 중지했습니다. 설정 → 연결에서 다른 모델을 고를 수 있습니다.',
    '{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → Verbindungen „Key prüfen“ klicken.':
        '{ki}: 질문과 이미지가 어디로 가는지 먼저 확인하세요 – 설정 → 연결에서 ‘키 확인’을 클릭하세요.',
    'Astra – am genauesten, viermal so teuer wie Sol':
        'Astra – 가장 정확함, Sol의 네 배 가격',
    'Sol – empfohlen':
        'Sol – 추천',
    'Terra – halber Preis von Sol':
        'Terra – Sol의 절반 가격',
    'Luna – am günstigsten':
        'Luna – 가장 저렴',
    '{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste gefragt.':
        '{ki}: 여러 모델을 더 이상 사용할 수 없습니다 – 다시 시도하면 다음 모델에 묻습니다.',
    'Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert wird. Speichern lässt Fog Scout nie zu.':
        'Google이 "저장하지 않음"을 받아들이지 않았습니다 – 그곳에 아무것도 저장되지 않도록 중단했습니다. Fog Scout는 저장을 절대 허용하지 않습니다.',
    'Neustart nötig':
        '다시 시작 필요',
    'nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden':
        '저장되지 않음 – 설정을 쓸 수 없습니다. 이 키는 종료할 때까지만 유효합니다',
    'Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der neue Key bleibt.':
        '삭제한 이전 키가 이 PC의 파일에 아직 남아 있을 수 있습니다 – “키 삭제”가 다시 시도하며 새 키는 유지됩니다.',
    'Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast.':
        '여기는 다른 화면입니다. {ki}의 답변은 질문한 화면에만 해당합니다.',
    'Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie nicht.':
        '주의: “저장할 때 적용”이 꺼져 있습니다 – 검열 상자로 가린 상태로 확인했지만 내보내기에서는 가려지지 않습니다.',
    'Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export ist die Stelle ausserhalb ihrer Zeit zu sehen.':
        '주의: 검열 상자 {n}개는 컷 전체에 적용되지 않습니다 – 확인할 때는 계속 가렸지만 내보내기에서는 해당 시간 외에 그 위치가 보입니다.',
    'KI-Karte nach dem Ersetzen der Einstellungen':
        '설정 교체 후 AI 카드',
    'Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.':
        '가격을 알 수 없는 모델에 대한 요청 제외: 이번 세션 {n}건, 이번 달 {m}건.',
    '{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten.':
        '{ki}: 설정이 교체되었습니다 – 먼저 Fog Scout를 다시 시작하세요.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch einmal fragen.':
        '그 사이 AI 서비스, 키 또는 허용이 바뀌었습니다 – 이 결과는 더 이상 유효하지 않습니다. 다시 물어보세요.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch einmal fragen.':
        '그 사이 AI 서비스, 키 또는 허용이 바뀌었습니다 – 아무것도 사용하지 않았습니다. 다시 물어보세요.',
    '{model} – Preis unbekannt':
        '{model} – 가격 알 수 없음',
    'Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter „Modell“ selbst wählen.':
        '새 모델: {model}(가격 알 수 없음 – 자동으로 사용하지 않음). "모델"에서 직접 선택할 수 있습니다.',
    'unbekannt':
        '알 수 없음',
    'Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der {ki_site}.':
        '비용: 알 수 없음 – Fog Scout는 {model}의 가격을 모릅니다. 결제는 {ki_site}에서 이루어집니다.',
    'Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.':
        '가격을 알 수 없는 모델에 보낸 요청 {n}개는 제외되었습니다.',
    '{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.':
        '{ki}: 여기서는 키를 삭제했지만 설정을 저장하지 못했습니다 – 이 PC의 파일에 아직 남아 있을 수 있습니다. "키 삭제"를 다시 클릭하세요.',
    "Nicht gespeichert – der bisherige Key gilt weiter.":
        "저장하지 않았습니다 – 기존 키가 계속 유효합니다.",
    # FSC-0012: back and forward between the pages
    'Vorwärts':
        '앞으로',
    'Seite zurück':
        '이전 페이지로',
    'Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).':
        '이전 페이지와 섹션으로 돌아갑니다(Alt+← 또는 마우스의 뒤로 버튼).',
    'Seite vor':
        '다음 페이지로',
    'Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).':
        '뒤로 간 다음 다시 앞으로 갑니다(Alt+→ 또는 마우스의 앞으로 버튼).',
    # FSC-0045
    'Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe jede Zeichnung vor dem Export.':
        '이 프로젝트에는 확대와 그림이 있습니다. 이전 버전에서는 이 경우 그림 위치가 잘못 표시되었습니다. 내보내기 전에 모든 그림을 확인하세요.',
    'Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.':
        '제안은 {file}의 것입니다 – 이 녹화의 화면에서만 적용할 수 있습니다.',
    'Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe jeden Kasten vor dem Export.':
        '이 프로젝트에는 확대와 가리기 상자가 있습니다. 이전 버전에서는 이 경우 상자 위치가 잘못 표시되었습니다. 내보내기 전에 모든 상자를 확인하세요.',
    'Erneut auf YouTube hochladen …':
        'YouTube에 다시 업로드 …',
    'Erneut auf YouTube hochladen':
        'YouTube에 다시 업로드',
    'Hochladen':
        '업로드',
    '{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.':
        '{file}을(를) 다시 업로드할까요?\n\n이전 동영상이 아직 있다면 YouTube에 그대로 남습니다. 이 업로드는 일일 한도에 포함됩니다. 완료되면 여기의 링크가 새 동영상으로 연결됩니다.',
    'Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton hochladen“ so, wie sie jetzt sind.':
        'YouTube 업로드가 대기 중인 동안에는 즉석 클립의 소리 선택과 ‘들리는 소리만 업로드’ 설정이 지금 그대로 유지됩니다.',
    'Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch':
        '대기열이 저장되지 않음({error}) – 저장될 때까지 아무것도 업로드하지 않습니다',
    'Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch':
        '대기열을 읽을 수 없음({error}) – 읽을 수 있을 때까지 아무것도 업로드하지 않습니다',
    'YouTube: {why}':
        'YouTube: {why}',
    'YouTube nimmt keine Daten mehr an':
        'YouTube가 더 이상 데이터를 받지 않습니다',
    'YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen':
        'YouTube: 동영상이 이미 올라갔을 수 있습니다 – YouTube에서 확인하세요',
    'wartet auf deine Antwort':
        '답변을 기다리는 중',
    'YouTube bestätigt den Upload nicht':
        'YouTube가 업로드를 확인해 주지 않습니다',
    'die Datei ist gerade nicht lesbar':
        '지금은 파일을 읽을 수 없습니다',
    'der Aufnahme-Index ist gerade nicht lesbar':
        '지금은 녹화 색인을 읽을 수 없습니다',
    'wartet auf den YouTube-Upload oder ist in einem Editor offen':
        'YouTube 업로드 대기 중이거나 편집기에서 열려 있음',
    'die Warteschlange ist gerade nicht lesbar':
        '지금은 대기열을 읽을 수 없습니다',
    'Tageskontingent aufgebraucht':
        '일일 할당량 소진',
    'YouTube: nicht herausgenommen – {file}: {why}':
        'YouTube: 대기열에서 제거되지 않음 – {file}: {why}',
    'YouTube: nicht eingereiht – {file}: {why}':
        'YouTube: 대기열에 추가되지 않음 – {file}: {why}',
    'Wartende YouTube-Uploads':
        '대기 중인 YouTube 업로드',
    'Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen gewählt ist. „Nicht hochladen“ nimmt sie aus der Warteschlange, die Dateien bleiben.':
        '이전 업로드가 아직 대기 중입니다({n}):\n\n{files}\n\nYouTube에 업로드할까요? 답변할 때까지 하나도 업로드되지 않습니다. 소리에는 지금 설정에서 선택한 내용이 적용됩니다. ‘업로드 안 함’을 누르면 대기열에서 빠지고 파일은 그대로 남습니다.',
    '… und {n} weitere':
        '… 외 {n}개',
    'Nicht hochladen':
        '업로드 안 함',
    'YouTube: {n} Uploads von früher aus der Warteschlange genommen.':
        'YouTube: 이전 업로드 {n}개를 대기열에서 뺐습니다.',
    'YouTube: {n} Uploads von früher freigegeben.':
        'YouTube: 이전 업로드 {n}개를 허용했습니다.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.':
        'YouTube: 아직 저장되지 않았습니다. 저장되기 전에 Fog Scout가 종료되면 {file}은(는) 업로드되지 않습니다.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start wieder in der Warteschlange.':
        'YouTube: 아직 저장되지 않았습니다. 저장되기 전에 Fog Scout가 종료되면 다음 시작 때 {file}이(가) 다시 대기열에 있습니다.',
    'YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als {file} daneben.':
        'YouTube: 업로드 대기열을 읽을 수 없어 빈 상태로 시작합니다. 이전 파일은 옆에 {file}(으)로 남아 있습니다.',
    'YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout das Video nicht noch einmal hoch.':
        'YouTube: {file}이(가) 이미 올라갔을 수 있습니다 – YouTube에서 확인하세요. Fog Scout가 이 동영상을 스스로 다시 업로드하지는 않습니다.',
    'YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob ihre Uploads hochgehen.':
        'YouTube: 대기열을 비울 수 없습니다. 다음에 시작할 때 Fog Scout가 업로드할지 묻습니다.',
    'In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.':
        '{files}의 소리는 분리할 수 없습니다. 꺼져 있지만 그 부분에서는 계속 들릴 수 있습니다: {sources}.',
    'Trotzdem exportieren':
        '그래도 내보내기',
    'Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.':
        '오디오 트랙이 하나입니다: 평소에 끄는 {source}도 여기에 들어 있습니다.',
    'Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.':
        '{files}에 별도 트랙이 없어 이 녹화에서는 클립에 들어가지 않습니다: {sources}.',
    '{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, auch was für diesen Clip ausgeschaltet war.':
        '{files}은(는) 소리를 확실히 분리할 수 없어 무음입니다. 내보내면 이 클립에서 껐던 소스까지 다시 들립니다.',
    'Ohne diesen Ton exportieren':
        '이 소리 없이 내보내기',
    'Exportiert den Clip, die genannten Quellen fehlen darin.':
        '클립을 내보냅니다. 표시된 소스는 들어가지 않습니다.',
    'Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        '클립용으로 선택한 소리를 확실히 분리할 수 없어 소리가 없습니다 – 편집기에서 되살릴 수 있습니다.',
    'Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        '소리가 없습니다: 클립용으로 선택한 소리 소스 중 이 녹화에 따로 녹음된 것이 없습니다.',
    'Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        '선택한 소리를 확실히 분리할 수 없어 인스턴트 클립에 소리가 없습니다 – 편집기에서 되살릴 수 있습니다.',
    'YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand.':
        'YouTube: 소리가 없는 인스턴트 클립은 자동으로 업로드되지 않고 직접 올려야 합니다.',
    'Als neue Vorlage speichern':
        '새 프리셋으로 저장',
    'Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.':
        '모든 요소의 위치와 크기를 입력한 이름의 새 프리셋으로 저장합니다. 이후 위의 「프리셋」에서 고를 수 있습니다. 같은 이름이 이미 있으면 기존 프리셋을 바꾸기 전에 Fog Scout가 물어봅니다.',
    'Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie sind. Ohne diesen Klick ändert sich eine Vorlage nie.':
        '확인을 거쳐 현재 배치(모든 요소의 위치와 크기)를 선택한 내 프리셋에 기록합니다. 내 프리셋에만 해당하며, 기본 제공 프리셋은 그대로입니다. 이 버튼을 누르지 않으면 프리셋은 바뀌지 않습니다.',
    'Vorlage speichern':
        '프리셋 저장',
    'Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, geht verloren.':
        '프리셋 ‘{name}’을(를) 현재 배치로 덮어쓸까요? 기존 내용은 사라집니다.',
    'Überschreiben':
        '덮어쓰기',
    'Layout für {size}, automatisch geladen':
        '{size}의 레이아웃, 자동으로 불러옴',
    'Vorlage: {name}':
        '프리셋: {name}',
    'Keine Vorlage angewendet':
        '적용된 프리셋 없음',
    'gespeichert':
        '저장됨',
    'geändert, nicht gespeichert':
        '변경됨, 저장 안 됨',
    'geändert':
        '변경됨',
    'angewendet':
        '적용됨',
    'automatisch angewendet':
        '자동 적용됨',
    'Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein.':
        '프리셋은 저절로 바뀌지 않습니다. 「저장」을 눌러야 현재 배치가 기록됩니다.',
    'Gemerkte Fenstergrössen: {n}':
        '기억된 창 크기: {n}',
    'Ausrichtung':
        '방향',
    'Quer (nebeneinander)':
        '가로 (옆으로)',
    'Hoch (untereinander)':
        '세로 (위아래로)',
    # FSC-0088
    "Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.":
        "여기에는 게임 화면 옆에 검은 여백이 없어 이 위치에서는 시스템 값이 보이지 않습니다. ‘맵 바로 위’ 또는 ‘사용자 지정 위치’를 선택하세요.",
    "ohne schwarzen Rand nicht zu sehen – Platz wählen":
        "검은 여백이 없으면 보이지 않음 – 위치 선택",
    "Leiste (eine Zeile oben)": "막대(위쪽 한 줄)",   # FSC-0089
    "Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin.":
        "막대는 위쪽 가운데에 있습니다. ‘사용자 지정 위치’로 다른 곳에 둘 수 있습니다.",
    "Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.": "삭제된 항목이 없습니다: {file}이(가) 더 이상 없거나 이제 다른 파일입니다.",
    # FSC-0080: the column on the right of the big editor
    "Text & Zoom": "텍스트·확대",
    "Mehr": "더보기",
    "Namen und anderes im Bild verdecken": "화면의 이름 등을 가립니다",
    "Text, Pfeile und Formen, dazu die Kamerafahrt": "텍스트, 화살표, 도형과 카메라 이동",
    "Tonquellen und Musik": "소리 소스와 음악",
    "Alle übrigen Funktionen": "나머지 모든 기능",
    "Tempo und rückwärts": "속도와 역재생",
    "Helligkeit und Farbe": "밝기와 색",
    "Ausschnitt und Blenden": "자르기와 페이드",
    "Mehr Material": "추가 자료",
    "Eingaben einblenden": "입력 표시",
    "Finden": "찾기",
    "Marken und Momente": "표시와 순간",
    "KI und Vorlagen": "AI와 템플릿",
    "Ausgabe": "출력",
    "Short mit Untertiteln": "자막 있는 쇼츠",
    "Format und Qualität": "형식과 화질",
    "Einen Clip auf der Zeitleiste anklicken.": "타임라인에서 클립을 클릭하세요.",
    "Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben.": "이 녹화에는 기록된 입력이 없습니다.",
    "Diese Regler gelten für das Format „Short / TikTok (9:16)“.": "이 설정은 ‘쇼츠 / TikTok(9:16)’ 형식에 적용됩니다.",
    "Format „Short / TikTok (9:16)“ einstellen": "‘쇼츠 / TikTok(9:16)’로 설정",
    "Funktion suchen": "기능 검색",
    "Funktion suchen …": "기능 검색 …",
    "Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F).": "오른쪽의 모든 기능을 다른 말로도 찾습니다(Ctrl+F).",
    "Oben anheften: eigener Knopf unter den vier": "위에 고정: 네 버튼 아래에 전용 버튼",
    "Oben nicht mehr anheften": "고정 해제",
    "Höchstens zwei – zuerst eine andere Nadel lösen.": "최대 두 개입니다. 먼저 다른 고정을 해제하세요.",
    "Marken": "표시",
    "KI": "AI",
    "Short": "쇼츠",
    "Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück).": "이 클립의 상자를 모두 제거합니다(Ctrl+Z로 되돌리기).",
    "Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“.": "형식은 ‘쇼츠 / TikTok(9:16)’로 유지됩니다. ‘형식과 화질’에서 바꿀 수 있습니다.",
    "Gilt für Clip {n}.": "클립 {n}에 적용됩니다.",
    "Gilt für den Clip unter dem Abspielkopf.": "재생 헤드 아래의 클립에 적용됩니다.",
    "Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.": "{ki} 요청 결과: ‘더보기’ → ‘AI와 템플릿’.",
    "Vorher prüfen lassen: KI und Vorlagen …": "먼저 검사: AI와 템플릿 …",
    "Zensur-Kästen aus der Vorschau übernommen: {n}.": "미리보기에서 가져온 가리기 상자: {n}개.",
    "Bild als Foto speichern": "화면을 사진으로 저장",
    "Bereich herausgeschnitten.": "구간을 잘라냈습니다.",
    "Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben.": "전체가 사라지게 됩니다. 최소한 한 조각은 남아야 합니다.",
    "Der Bereich ist zu kurz.": "구간이 너무 짧습니다.",
    "Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür.": "구간이 이미 이 속도이거나 바꾸기에는 너무 짧습니다.",
    "Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern.": "구간 표시: 타임라인 위를 드래그합니다(이 버튼 없이 Shift를 누른 채로도 가능). 그런 다음 잘라내거나, 이 구간만 남기거나, 속도를 바꿀 수 있습니다.",
    "Nur das behalten": "이 구간만 남기기",
    "Nur der Bereich ist geblieben.": "구간만 남겼습니다.",
    "Rausschneiden": "잘라내기",
    "Tempo des Bereichs geändert.": "구간의 속도를 바꿨습니다.",
    "Tempo ändern": "속도 바꾸기",
    "Untertitel darin, die mit weg sind: {n}.": "그 안에 있어 함께 삭제된 자막: {n}.",
    "gekürzt, wird darum genau geschnitten: Speichern dauert länger": "길이를 줄여서 정확하게 자릅니다: 저장이 더 오래 걸립니다",
    "Über die Zeitleiste ziehen, um einen Bereich zu markieren.": "타임라인 위를 드래그해 구간을 표시하세요.",
    "Bereich|Zeitleiste": "구간",
    "Nur hier zensieren": "여기만 가리기",
    "Neuen Kasten aufziehen oder „Namen“: Er gilt nur von {a} bis {b} im Clip.": "새 상자를 그리거나 “이름”을(를) 사용하세요. 클립의 {a}부터 {b}까지만 적용됩니다.",
    "Zensiert nur von {a} bis {b} im Clip.": "클립의 {a}부터 {b}까지만 가립니다.",
    "{n} Kästen, einer je Stelle – einzeln verschieben.": "상자 {n}개, 위치마다 하나씩입니다. 하나씩 옮기세요.",
    "Dieser Kasten ist schon da und gilt überall.": "이 상자는 이미 있으며 전체에 적용됩니다.",
    "Hier einfügen": "여기에 삽입",
    "Zensurkasten": "가리기 상자",
    "1 Bild zurück": "1프레임 뒤로",
    "1 Bild vor": "1프레임 앞으로",
    "Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt.":
        "왼쪽 라이브러리에서 녹화를 타임라인으로 끌어오면 끝에 추가됩니다.",
    "Montage": "몽타주",
    "Weitere Aufnahmen (Montage)": "다른 녹화 (몽타주)",
    "Zeichen auf der Zeitleiste": "타임라인의 기호",
    "Zeichen auf der Zeitleiste erklären, ein/aus.": "타임라인 기호 설명 켜기/끄기.",
    "{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.": "텍스트 위치 {n}곳 찾음 – ‘가리기’에서 적용하거나 버릴 수 있습니다.",
    # FSC-0096
    'Kontakt':
        '연락처',
    'Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.':
        '질문, 오류, 아이디어: Discord의 {name} 또는 GitHub로 알려 주세요.',
    'Namen kopieren':
        '이름 복사',
    'Discord-Profil öffnen':
        'Discord 프로필 열기',
    'Fehler melden':
        '오류 신고',
    'Idee oder Feedback':
        '아이디어 또는 피드백',
    'Feedback auf GitHub':
        'GitHub에서 피드백',
    'Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto.':
        '브라우저에서 양식을 엽니다. GitHub 계정이 필요합니다.',
    'Kopiert: {name}':
        '복사됨: {name}',
    'Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.':
        'Discord 이름을 복사합니다. Discord의 ‘친구 추가’에 붙여 넣으세요.',
    'Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.':
        '브라우저에서 Discord 프로필을 엽니다. 브라우저에서 Discord에 로그인되어 있어야 합니다.',
    'Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus „Diagnose kopieren“ (Seite Log) hilft beim Suchen.':
        '브라우저에서 오류 신고용 GitHub 양식을 엽니다. Fog Scout는 아무것도 직접 보내지 않습니다. ‘진단 정보 복사’(로그 페이지)의 텍스트가 원인을 찾는 데 도움이 됩니다.',
    'Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.':
        '브라우저에서 아이디어와 피드백용 GitHub 양식을 엽니다. Fog Scout는 아무것도 직접 보내지 않습니다.',
    'Diese Aufnahme hat keinen Ton.':
        '이 녹화에는 소리가 없습니다.',
    'Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil.':
        '이를 위해 OBS에서: 설정 → 출력 → 출력 방식 ‘고급’ → 녹화 탭 → 오디오 트랙 1–5 체크. 프로그램은 DBD가 시작될 때 이를 확인해 ‘녹화’ 페이지에 알려 주며, OBS 프로필은 바꾸지 않습니다.',
    'Aufnehmen mit:':
        '녹화 방법:',
    'Fog Scout (ohne OBS)':
        'Fog Scout(OBS 없이)',
    'neu':
        '신규',
    'Fog Scout nimmt selbst auf':
        'Fog Scout가 직접 녹화합니다',
    'Verstanden, einschalten':
        '확인했습니다, 켜기',
    'Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest.':
        'Dead by Daylight 창과 PC에서 재생되는 모든 소리(음악 포함)가 녹화됩니다. 이후 ‘소리’에서 ‘DBD’를 켜면 게임 소리만 녹음합니다.',
    'Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch einverstanden sind, sonst kann es strafbar sein.':
        '목소리: Discord 앱은 직접 켜지 않는 한 녹음되지 않습니다. 녹화 중에 앱이 시작되면 잠깐 누군가의 목소리가 들릴 수 있습니다. 브라우저의 Discord, TeamSpeak 등은 항상 함께 녹음됩니다. 통화에 참여한 모든 사람이 동의한 경우에만 녹화하세요. 그렇지 않으면 처벌받을 수 있습니다.',
    'Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht.':
        '화면: DBD를 ‘창 모드 전체 화면’으로 설정하세요. 실제 전체 화면에서는 작동하지 않습니다.',
    'Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. Es löscht das selbst wieder.':
        'F8과 사전 녹화를 위해 DBD가 실행되는 동안 Fog Scout가 녹화 폴더에 계속 기록합니다(일시적으로 최대 약 3.3GB). 이후 스스로 삭제합니다.',
    'Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt.':
        '동영상은 내 폴더에 남습니다. YouTube를 사용할 때만 업로드됩니다.',
    'Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.':
        '클립에는 게임 소리만 선택하셨습니다. 여기서는 ‘소리’의 ‘DBD’가 그것입니다. PC 소리를 넣으려면 ‘클립’에서 체크하세요.',
    'Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Discord 앱의 소리를 별도 트랙에 녹음합니다. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.',
    "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "내 마이크를 별도 트랙에 녹음합니다. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.",
    "Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. Der PC-Ton kommt von allen Ausgabegeräten.":
        "끄기는 바로, 켜기는 다음 녹화부터 적용됩니다. PC 소리는 모든 출력 장치에서 녹음됩니다.",
    'Nur das DBD-Fenster, ohne Overlay.':
        'DBD 창만, 오버레이 없이.',
    'Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen Programmen sein.':
        '즉석 클립과 라운드 업로드에 들어가는 PC 소리입니다. 음악이나 다른 프로그램의 목소리가 포함될 수도 있습니다.',
    'Sekunden vor der Runde mitspeichern':
        '라운드 직전 몇 초도 저장',
    'Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\nNur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.':
        'Fog Scout가 DBD 창을 직접 녹화하고 라운드마다 시작하고 멈춥니다. OBS는 필요 없습니다.\nOBS에서만 가능: 장면 전환, 영상 속 오버레이, 화질 설정, 다른 개별 프로그램의 소리 소스, OBS 함께 시작.',
    'Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.':
        'DBD 창만 녹화합니다. DBD는 ‘창 모드 전체 화면’이어야 합니다.',
    'Während einer Aufnahme lässt sich das nicht umstellen.':
        '녹화 중에는 변경할 수 없습니다.',
    'Gilt ab der nächsten Aufnahme.':
        '다음 녹화부터 적용됩니다.',
    'Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es dafür nicht.':
        'Fog Scout가 로딩 화면이나 맵 배너에서 녹화를 시작하고 라운드 종료가 감지되면 멈춥니다. OBS는 필요 없습니다.',
    'Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.':
        '녹화가 맵 배너에서야 시작되더라도 라운드의 시작 부분이 함께 담깁니다. 이를 위해 DBD가 실행되는 동안 Fog Scout가 녹화 폴더에 계속 기록하고 필요 없는 부분은 스스로 삭제합니다.',
    'Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme verschoben und gelöscht.':
        '녹화할 때마다: 라운드 중 누른 키가 녹화 옆의 작은 파일에 저장됩니다 – 클립 편집기는 이를 트랙으로 보여 주고 카드를 동영상에 넣을 수 있습니다. 파일은 녹화와 함께 이동하고 삭제됩니다.',
    'Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.':
        'DBD가 작은 창(1920×1080보다 작거나 16:9보다 좁은 화면)에서 실행되면 프로그램은 마스터 스위치처럼 게임에 아무것도 표시하지 않습니다. 맵 인식, 통계, 녹화는 계속됩니다. 창이 다시 커지면 오버레이가 자동으로 돌아옵니다. DBD가 화면 전체를 채우면 오버레이는 그대로 표시됩니다.',
    'Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das Programm den Ordner trotzdem.':
        '라운드를 저장하는 폴더 – 예: 외장 드라이브. 드라이브 문자가 아니라 드라이브 자체를 기억합니다: 드라이브 문자가 바뀌어도 프로그램은 폴더를 찾습니다.',
    'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.':
        '맵 배너는 스폰 몇 초 후에 나옵니다. 이 상자를 켜면 로비 다음 로딩 화면이 나타나는 즉시 녹화가 시작됩니다 – 로비 없이, 스폰 포함. 녹화 이름은 나중에 배너로 정해집니다. 로딩 후 3분 동안 배너가 없으면 녹화가 끝나고 ‘알 수 없는 맵’이라는 이름이 붙습니다. 로딩 후 로비로 돌아가면 ‘매치 시작 안 됨’으로 끝납니다.',
    'Fog Scout zeigt nur, welche dieser Tasten gerade gedrückt sind: W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad (Knöpfe, Trigger, Sticks). Gelesen wird nur während einer Runde und nur, solange DBD das aktive Fenster ist – Tippen in anderen Programmen sieht Fog Scout nie. Nichts davon wird geloggt oder gesendet, und nichts geht an das Spiel; mit „Eingaben mit der Aufnahme speichern“ liegen die Tasten einer Runde als Datei neben ihrer Aufnahme (für den Clip-Editor). Eine offizielle Freigabe von Behaviour gibt es für solche Anzeigen nicht; sie geben keinen Spielvorteil.':
        'Fog Scout는 다음 키 중 지금 눌린 것만 표시합니다: W, A, S, D, Q, E, R, Space, Shift, Ctrl, 마우스 버튼, 게임패드(버튼, 트리거, 스틱). 라운드 중에만, DBD가 활성 창일 때만 읽습니다 – Fog Scout는 다른 프로그램에서 입력하는 내용을 절대 보지 않습니다. 이 중 어떤 것도 기록하거나 전송하지 않고 게임에 아무것도 보내지 않습니다. ‘녹화와 함께 입력 저장’을 켜면 라운드의 키가 녹화 옆에 파일로 보관됩니다(클립 편집기용). Behaviour가 이런 표시를 공식적으로 승인한 적은 없으며, 게임에서 이점을 주지 않습니다.',
    'Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.':
        '녹화와 즉석 클립에는 들리는 소리 외에도 제외한 것까지 모든 소스가 각각 별도 트랙으로 들어 있습니다. 켬: 오디오 트랙을 최대 하나만 업로드합니다. 클립은 재생할 때 들리는 소리(모든 소스를 껐다면 소리 없음)이고, 라운드는 즉석 클립용으로 선택한 소스의 믹스입니다. 이를 위해 선택했다면 Discord와 마이크도 들어 있습니다. 1.61 이전 버전의 라운드와 클립이나 OBS에서 소리를 변경한 직후처럼 어떤 소스가 어디에 있는지 확실하지 않으면 업로드하지 않고 알려 줍니다. Fog Scout는 녹화할 때 보고된 트랙을 따르며 소리 자체는 확인하지 않습니다. 원본 파일은 그대로이며 이를 위해 만든 사본은 업로드 후 삭제됩니다. 끔: 파일을 모든 오디오 트랙과 함께 업로드합니다.',
    'Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und räumt alte Aufnahmen nach Grösse auf.':
        'OBS가 있든 없든 Fog Scout가 모든 라운드를 녹화하고, 파일 이름을 맵과 살인마로 붙이고, F8로 마크를 남기며, 오래된 녹화를 용량에 맞춰 정리합니다.',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        '녹화에는 Discord, 마이크, PC 소리를 통해 다른 사람의 목소리도 들릴 수 있습니다. 미리 알려 주고, 통화에 참여한 모두가 동의할 때만 녹화하세요. 많은 지역에서 이는 의무입니다. 즉석 클립(F8)과 YouTube 업로드도 마찬가지입니다.',
    'Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Discord를 다시 빼려면: Discord는 별도 트랙에 들어 있습니다. 클립 편집기에서 Discord를 끄고 다시 저장하세요 – 새 파일에는 Discord가 없습니다. 녹화와 즉석 클립 자체에는 소리가 남습니다. YouTube로 보낼 소리는 설정 → 연결 → YouTube에서 정합니다.',
    'Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.':
        'PC 소리와 배경에는 음악과 다른 프로그램의 목소리가 들어 있을 수 있습니다. 음악의 권리는 다른 사람에게 있을 수 있습니다.',
    'Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        '즉석 클립에 들어가는 마이크 소리입니다. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.',
    'F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        'F8은 마지막 몇 초를 MP4로 ‘Clips’ 폴더에 저장합니다 – 화면은 다시 인코딩하지 않아 몇 초면 됩니다. 트랙 1은 아래에서 고른 소리 믹스이고(어디서나 재생됨), 그 뒤에 선택한 소스가 클립 편집기용으로 하나씩 들어 있습니다. 이를 위해 DBD가 실행되는 동안 Fog Scout가 녹화 폴더에 계속 기록하고 필요 없는 부분은 스스로 삭제합니다. F8은 라운드 녹화에 표시도 계속 남깁니다.',
    'PC-Ton':
        'PC 소리',
    'Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'DBD와 Discord 앱을 제외하고 PC가 재생하는 나머지 모든 소리를 별도의 오디오 트랙에 담습니다. 음악, 브라우저, 다른 음성 프로그램도 포함됩니다.',
    'Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen.':
        '녹화에 배경 소리가 없습니다: Windows가 제공하지 않거나 Discord 프로그램이 두 개 열려 있습니다.',
    'Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf.':
        '녹화에 DBD 소리가 없습니다: Windows가 제공하지 않습니다. Fog Scout는 대신 다른 소리를 녹음하지 않습니다.',
    'Nur der Ton von Dead by Daylight.':
        'Dead by Daylight의 소리만.',
    'Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“.':
        'Dead by Daylight의 소리만, 음악·브라우저·다른 프로그램 제외. ‘PC 소리’를 대체합니다.',
    'Nur der Ton von DBD':
        'DBD 소리만',
    'Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus.':
        '그러면 Windows가 Dead by Daylight의 소리만 녹음합니다. 음악, 브라우저, 다른 프로그램의 소리는 빠지고 ‘PC 소리’는 꺼집니다.',
    'Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert.':
        '이를 위해 Fog Scout는 DBD 창의 프로세스 번호를 Windows에 알려 줍니다. 소리에만, 녹화하거나 마지막 몇 초를 보관하는 동안에만 사용하며 어디에도 저장하지 않습니다. 게임을 열거나 읽거나 변경하지 않습니다.',
    'Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt.':
        'Dead by Daylight의 제작사는 이를 확인하지도, 명시적으로 허용하지도 않았습니다.',
    'Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.':
        '지금 녹화 중입니다: 지금부터 이 녹화에는 게임 소리가 들어가지 않습니다. 라운드가 끝난 뒤에 바꾸는 것이 좋습니다.',
    'Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'PC에서 재생되는 모든 소리(Discord 앱 제외). 음악, 브라우저, 다른 음성 프로그램도 포함됩니다.',
    'Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton.':
        'Discord 음성 채팅. 끔 = 클립에 Discord 소리가 없습니다.',
    'Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.':
        '마이크. 끔 = 클립에 마이크 소리가 없습니다.',
    'Still in dieser Aufnahme: {names}.':
        '이 녹화에서 무음: {names}.',
    'Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.':
        '어느 오디오 트랙에 무엇이 들어 있는지 알 수 없습니다. 첫 번째 트랙이 들립니다.',
    'keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln, zum Beispiel weil sie den PC-Ton statt „DBD“ hat. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        "선택한 소리 소스 중 이 녹화에 따로 녹음된 것이 없습니다. 예를 들어 ‘DBD’ 대신 PC 소리가 들어 있는 경우입니다. '들리는 소리만 업로드'를 해제하면 모든 오디오 트랙과 함께 업로드됩니다",
    'Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        '인스턴트 클립에 소리가 없습니다: 선택한 소리 소스 중 이 녹화에 따로 녹음된 것이 없습니다.',
    'Diese Aufnahme lässt sich nicht pausieren.':
        '이 녹화는 일시 정지할 수 없습니다.',
    'mit dieser Aufnahme gibt es keine Sofort-Clips':
        '이 녹화에서는 인스턴트 클립을 쓸 수 없습니다',
    'Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.':
        'Discord는 여기서 별도의 오디오 트랙이 없습니다: 켜거나 끌 수만 있습니다.',
    'Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.':
        '게임은 여기서 별도의 오디오 트랙이 없습니다: 켜져 있는 동안 게임 음량이 전체 소리에 적용됩니다.',
    'Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.':
        '여기서는 소리를 재생할 수 없습니다. 화면은 계속 재생되며 내보내기에는 영향이 없습니다.',
    'Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …':
        '그래픽 카드가 중단되어 프로세서로 {file} 인코딩 중 …',
    'Kodiere {file} mit dem Prozessor … {n} %':
        '프로세서로 {file} 인코딩 중 … {n}%',
    'Export mit der Grafikkarte abgebrochen: {why}':
        '그래픽 카드로 내보내기가 중단되었습니다: {why}',
    'Der Prozessor hat übernommen.':
        '프로세서가 이어받았습니다.',
    'Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        '녹화가 검은 화면입니다({n}번째 연속 라운드): {file}. DBD의 그래픽 설정에서 ‘창 모드 전체 화면’을 선택하세요.',
    'Aufnahme liegt ausserhalb des Aufnahmeordners: {path}':
        '녹화가 녹화 폴더 밖에 있습니다: {path}',
    'Aufnahme nicht möglich':
        '녹화할 수 없음',
    'Aufnahme nicht möglich: {why}':
        '녹화할 수 없음: {why}',
    'Das Aufnahme-Laufwerk ist fast voll.':
        '녹화 드라이브가 거의 찼습니다.',
    'Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein.':
        'DBD 창의 너비가 4096픽셀을 넘어 그래픽 카드가 녹화할 수 없습니다. DBD에서 해상도를 낮추세요.',
    'Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei.':
        '녹화에 마이크 소리가 없습니다. Windows가 마이크를 찾지 못하거나 사용을 허용하지 않습니다.',
    'Der Aufnahmeordner ist nicht erreichbar.':
        '녹화 폴더에 접근할 수 없습니다.',
    'Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her.':
        '녹화에 PC 소리가 없습니다. Windows가 소리를 제공하지 않습니다.',
    'Die Aufnahme hat nicht reagiert.':
        '녹화가 응답하지 않았습니다.',
    'Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.':
        '녹화가 중단되었습니다. 자세한 내용은 로그에 있습니다.',
    'Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner.':
        '녹화를 하나의 파일로 합칠 수 없었습니다. 각 부분은 녹화 폴더에 남아 있습니다.',
    'Die letzten Sekunden liessen sich nicht speichern.':
        '마지막 몇 초를 저장할 수 없었습니다.',
    'Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen.':
        '녹화에 Discord가 없습니다. Discord가 열려 있지 않습니다. 실행되면 바로 녹음됩니다.',
    'Fog Scout versucht es später noch einmal.':
        'Fog Scout가 나중에 다시 시도합니다.',
    'Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation).':
        '녹화에 필요한 Windows 구성 요소가 없습니다(Media Foundation).',
    'Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon.':
        'Discord 프로그램이 두 개 열려 있습니다. 하나를 닫을 때까지 녹화에 PC 소리가 없습니다.',
    'Aufnahme sieht beschädigt aus ({why}): {file}':
        '녹화가 손상된 것 같습니다({why}): {file}',
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein oder starte DBD neu.':
        '녹화에 정지된 화면만 있습니다({n}번째 연속 라운드): {file}. DBD의 그래픽 설정에서 ‘창 모드 전체 화면’을 선택하거나 DBD를 다시 시작하세요.',
    'Aufnahmen mit Fog Scout':
        'Fog Scout로 녹화',
    'Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles.':
        '녹화가 멈췄습니다 – 이 게임의 나머지 또는 전체가 없습니다.',
    'Die Aufnahme war schon zu Ende':
        '녹화는 이미 끝났습니다',
    'Die Grafikkarte kann dieses Bild nicht aufnehmen.':
        '그래픽 카드가 이 화면을 녹화할 수 없습니다.',
    'Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.':
        '마지막 몇 초가 보관되지 않습니다: 다음 DBD 시작까지 즉석 클립(F8)과 사전 녹화가 없습니다.',
    'Die letzten {n} s':
        '마지막 {n}초',
    'Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten.':
        'Fog Scout가 관리자 권한으로 실행 중이라 녹화하지 않습니다. 일반 권한으로 시작하세요.',
    'Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'Fog Scout가 모든 라운드를 녹화합니다: 맵 배너에서 시작, 라운드 종료 시 중지. 끄기: 새 녹화와 F8 클립 없음 – 진행 중인 녹화는 평소처럼 라운드와 함께 끝납니다. 나머지는 모두 설정 → 녹화에 있습니다.',
    'Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'Fog Scout가 라운드마다 자동으로 녹화하고 맵과 역할로 이름을 붙입니다. F8로 클립을 저장하고 편집기에서 자릅니다.',
    'Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'DBD 화면이 없습니다. DBD의 그래픽 설정에서 ‘창 모드 전체 화면’을 선택하세요.',
    'Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        '지금은 다시 시작할 수 없습니다: 라운드나 녹화가 진행 중이거나 클립을 저장하는 중입니다. 나중에 다시 시도하세요.',
    'Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        '아직 녹화 없음 – 다음 맵 배너부터 녹화합니다. 라운드는 여기에, 클립(F8 또는 편집기에서)은 ‘클립’ 탭에 표시됩니다.',
    'Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        '업데이트 잠김: 녹화 중입니다. 다시 시작하면 녹화가 끝납니다. 녹화를 중지한 뒤 ‘업데이트 후 다시 시작’을 다시 클릭하세요.',
    'Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner geschrieben.':
        '녹화 중에는 아무것도 추가하지 않습니다 – 녹화가 녹화 폴더에 기록되고 있습니다.',
    'die Aufnahme endete vor dem Rundenende':
        '라운드가 끝나기 전에 녹화가 끝났습니다',
    'die Aufnahme ist nicht angelaufen':
        '녹화가 시작되지 않았습니다',
    'die Aufnahme liess sich nicht vorbereiten':
        '녹화를 준비할 수 없었습니다',
    'die letzten Sekunden laufen gerade nicht mit':
        '지금은 마지막 몇 초가 보관되지 않습니다',
    'die letzten Sekunden liessen sich nicht speichern':
        '마지막 몇 초를 저장할 수 없었습니다',
    'die letzten {n} s für F8 laufen mit':
        'F8용으로 마지막 {n}초 보관 중',
    'nicht benutzt':
        '사용 안 함',
    'nicht bereit':
        '준비되지 않음',
    'Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        '녹화 없음 – 라운드 녹화와 클립이 여기에 나타나며, ‘가져오기’로 다른 동영상 파일을 불러올 수 있습니다.',
    # ---- FSC-0112: the picture source in OBS
    'Bildquelle neu eingepasst: {name} ({old} → {new})': '화면 소스를 다시 맞춤: {name} ({old} → {new})',
    'Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → Transformieren → An Bildschirm anpassen“ (Strg+F).':
        '화면이 녹화 전체를 채우지 않습니다. OBS에서 소스 ‘{name}’을(를) 클릭한 뒤 ‘편집 → 변환 → 화면에 맞추기’(Ctrl+F)를 선택하세요.',
    # ---- FSC-0110: the pages of the big editor
    'Ab hier':
        '여기부터',
    'Bis hier':
        '여기까지',
    'Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie.':
        '색을 숫자로 입력합니다(예: #ff8800). Enter로 적용합니다.',
    'Diesen Kasten entfernen (Strg+Z holt ihn zurück).':
        '이 상자를 제거합니다(Ctrl+Z로 되돌림).',
    'Dieser Ton-Clip':
        '이 소리 클립',
    'Eigene Musik (Spur A2)':
        '내 음악(트랙 A2)',
    'Farbton':
        '색조',
    'Freie Farbe':
        '자유 색상',
    'Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt.':
        '자유 색상 – 클릭하면 아래에 선택란이 열리고 마지막 색이 기억됩니다.',
    'Ganze Aufnahme':
        '전체 녹화',
    'Gefundener Text':
        '찾은 텍스트',
    'Gespeichert':
        '저장됨',
    'Hinzufügen':
        '추가',
    'Kasten {n}':
        '상자 {n}',
    'Kästen in diesem Clip':
        '이 클립의 상자',
    'OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'OBS가 그곳에 아무것도 녹음하지 않았습니다. OBS에서 확인하세요: 녹화 장면에 소스가 있는지, 음소거가 아닌지, 트랙이 선택되었는지.',
    'Retusche':
        '보정',
    'Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur und Export-Einstellungen dieser Aufnahme.':
        '저장 = 계속 작업할 프로젝트(Ctrl+S): 이 녹화의 컷, 자르기, 그림, 가리기 및 내보내기 설정.',
    'Exportieren = das fertige Video.':
        '내보내기 = 완성된 동영상.',
    'Sättigung und Helligkeit':
        '채도와 밝기',
    'Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin.':
        '가리기가 꺼져 있습니다. 완성된 클립에는 상자가 들어가지 않습니다.',
    'Zuschauen':
        '관전',
    'in OBS aus':
        'OBS에서 꺼짐',
    'keine Quelle':
        '소스 없음',
    'nichts aufgenommen':
        '녹음된 것 없음',
    "Noch nichts geändert – das Projekt entsteht mit der ersten Änderung.":
        "아직 변경 사항이 없습니다 – 처음 변경하면 프로젝트가 만들어집니다.",
    "Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.": "YouTube에 업로드: 먼저 설정의 연결에서 YouTube를 연결하세요.",
    "Clip teilen": "클립 공유",
    "Das Video ist auf YouTube, sein Link kommt gleich.": "동영상이 YouTube에 있으며 링크가 곧 표시됩니다.",
    "Editor": "편집기",
    "Lautstärke: {n} %": "음량: {n} %",
    "Mehr: Aufnahmen nachtragen …": "더 보기: 누락된 녹화 추가 …",
    "Nur Spielbild": "게임 화면만",
    "Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige.": "게임 화면만: 녹화의 검은 테두리 없이. 표시에만 적용됩니다.",
    "Qualität und OBS-Werte": "화질과 OBS 값",
    "Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.": "이미 YouTube에 있습니다. 링크와 다시 업로드는 '…'에 있습니다.",
    "Ton aus / an": "소리 끄기 / 켜기",
    "Wartet schon auf das Hochladen zu YouTube.": "이미 YouTube 업로드를 기다리고 있습니다.",
    "{n} Aufnahmen markiert": "녹화 {n}개 선택됨",
    "{n} Clips markiert": "클립 {n}개 선택됨",
    "Alle zurücksetzen": "모두 초기화",
    "Anzeige im Spiel": "게임 내 표시",
    "Automatik und Farben": "자동 및 색상",
    "Bei einem Down stoppen": "쓰러지면 정지",
    "Chase starten": "추격 시작",
    "Chase stoppen": "추격 정지",
    "Die längere Chase bekommt den Punkt.": "더 긴 추격이 점수를 얻습니다.",
    "Dort lässt es sich auch mit der Maus verschieben.": "거기서는 마우스로도 옮길 수 있습니다.",
    "Dunkle Fläche": "어두운 배경",
    "Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki.": "다시 누르면 새로 시작합니다. 시간은 최고 단계 기준이며 Dead by Daylight Wiki를 따릅니다.",
    "Hook-Stufen zeigen": "갈고리 단계 표시",
    "Im Overlay …": "오버레이에서 …",
    "Im Spiel": "게임에서",
    "Noch keine Runde – sie steht hier, sobald beide Seiten dran waren.": "아직 라운드가 없습니다 – 양쪽 차례가 끝나면 여기에 나타납니다.",
    "Punkt geholt": "점수 획득",
    "Punkt: {name}": "점수: {name}",
    "Runde {n}": "라운드 {n}",
    "Seite wechseln": "쪽 바꾸기",
    "Taste für „{action}“": "'{action}' 키",
    "Ton am Ende": "끝날 때 소리",
    "Unentschieden": "무승부",
    "Unhook automatisch starten": "구출 자동 시작",
    "höchstens 10 s darunter": "10초 이내로 짧음",
    "ist als Nächstes dran": "다음 차례",
    "länger als der Gegner": "상대보다 김",
    "s": "초",
    "weiter darunter": "그보다 더 짧음",
    # FSC-0095: the guide for the match data
    "Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog Scout das übernehmen.":
        "이제부터는 플레이 후 통계 페이지만 열면 됩니다. 설정 → 매치 데이터에서 Fog Scout에 맡길 수도 있습니다.",
    "Adresse kopieren":
        "주소 복사",
    "Adresse kopiert.":
        "주소를 복사했습니다.",
    "Anderer":
        "기타",
    "Anleitung öffnen":
        "안내 열기",
    "Auf Tampermonkey klicken und „Berechtigungen“ öffnen.":
        "Tampermonkey를 클릭하고 ‘권한’을 엽니다.",
    "Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.":
        "페이지에서 사용하는 브라우저를 고르고 확장 프로그램을 추가합니다.",
    "Auf der Stats-Seite anmelden":
        "통계 페이지에 로그인",
    "Bei Tampermonkey auf „Details“ klicken.":
        "Tampermonkey의 ‘세부정보’를 클릭합니다.",
    "Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?":
        "통계 페이지에 로그인되어 있고 매치가 보이나요?",
    "Das Einrichten dauert ein paar Minuten und ist nur einmal nötig.":
        "설정은 몇 분이면 끝나고 한 번만 하면 됩니다.",
    "Das Skript liess sich nicht kopieren. Mehr dazu steht im Log.":
        "스크립트를 복사할 수 없습니다. 자세한 내용은 로그에 있습니다.",
    "Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert keine Namen anderer Spieler.":
        "스크립트는 통계 페이지가 직접 불러오는 내용만 읽습니다. 추가로 요청하는 것은 없으며 다른 플레이어의 이름도 저장하지 않습니다.",
    "Dein Login bleibt im Browser, Fog Scout sieht ihn nie.":
        "로그인 정보는 브라우저에만 남고 Fog Scout는 절대 볼 수 없습니다.",
    "Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.":
        "스크립트가 오래되었습니다. ‘스크립트 설치’를 클릭하고 Tampermonkey에서 확인하세요.",
    "Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus („Developer mode“).":
        "사용자 스크립트 스위치(‘Allow User Scripts’)나 개발자 모드(‘Developer mode’)를 켭니다.",
    "Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen Match-Dateien und löscht sie danach.":
        "브라우저가 다운로드를 저장하는 폴더입니다. Fog Scout는 그곳에서 자신의 매치 파일만 읽고 이후 삭제합니다.",
    "Die Adresse kopieren und oben im Browser einfügen: {address}":
        "주소를 복사해 브라우저 상단에 붙여 넣습니다: {address}",
    "Die Anleitung zeigt die Schritte für diesen Browser.":
        "안내에 이 브라우저용 단계가 표시됩니다.",
    "Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.":
        "파일을 삭제할 수 없습니다. 직접 지울 수 있습니다.",
    "Die Seite der Erweiterungen öffnen und Tampermonkey suchen.":
        "확장 프로그램 페이지를 열고 Tampermonkey를 찾습니다.",
    "Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.":
        "페이지를 열 수 없습니다. 주소를 브라우저에 복사하세요.",
    "Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.":
        "연결은 정상입니다. 다만 통계 페이지에 아직 매치가 없습니다.",
    "Diesen Ordner gibt es gerade nicht: {folder}":
        "이 폴더는 지금 없습니다: {folder}",
    "Dieser Ordner lässt sich nicht lesen: {folder}":
        "이 폴더를 읽을 수 없습니다: {folder}",
    "Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt weiter.":
        "Fog Scout를 브라우저 옆에 열어 두세요. 안내를 닫아도 나중에 같은 단계에서 이어집니다.",
    "Schliesst die Anleitung. Sie merkt sich, wo du bist.":
        "안내를 닫습니다. 어디까지 했는지 기억합니다.",
    "Ereignisse":
        "이벤트",
    "Notiz":
        "메모",
    "Datum":
        "날짜",
    "Punkte":
        "점수",
    "Angaben zur Runde":
        "라운드 정보",
    "Ein Klick springt kurz davor ins Video.":
        "클릭하면 영상에서 그 직전으로 이동합니다.",
    "Einen Schritt zurück.":
        "한 단계 뒤로 갑니다.",
    "Es kommt nichts an?":
        "아무것도 오지 않나요?",
    "Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.":
        "이미 매치 {n}개가 저장되어 있습니다. 그래도 단계를 진행할 수 있습니다.",
    "Genaue Kills, Escapes und Bloodpoints":
        "정확한 킬, 탈출, 블러드포인트",
    "Geschafft":
        "완료",
    "Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf Englisch „Developer mode“.":
        "이 스위치가 없으면: 확장 프로그램 페이지에서 개발자 모드(영어로 ‘Developer mode’)를 켭니다.",
    "Hilfe von Tampermonkey":
        "Tampermonkey 도움말",
    "In welchen Ordner speichert dein Browser?":
        "브라우저가 어느 폴더에 저장하나요?",
    "Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?":
        "스크립트가 Tampermonkey에 있고, 켜져 있고, 전체가 붙여 넣어졌나요?",
    "Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden.":
        "3단계의 스위치가 켜져 있나요? 그다음 통계 페이지를 새로 고치세요.",
    "Je nach Version des Browsers heissen die Schalter etwas anders.":
        "브라우저 버전에 따라 스위치 이름이 조금 다릅니다.",
    "Kopiert das Skript in die Zwischenablage.":
        "스크립트를 클립보드에 복사합니다.",
    "Kopiert die Adresse in die Zwischenablage.":
        "주소를 클립보드에 복사합니다.",
    "Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.":
        "복사했습니다. Tampermonkey에서 ‘새 스크립트 만들기’를 선택하고 모두 바꾼(Ctrl+A, Ctrl+V) 뒤 Ctrl+S로 저장하세요.",
    "Match-Daten einrichten":
        "매치 데이터 설정",
    "Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg.":
        "둘 다 찾을 수 없나요? Tampermonkey 도움말에 방법이 나와 있습니다.",
    "Nimm das Konto, mit dem du spielst.":
        "게임할 때 쓰는 계정을 사용하세요.",
    "Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu.":
        "통계 페이지에 로그인할 때 쓰는 것을 고르세요. 다음 단계가 그에 맞게 표시됩니다.",
    "Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen.":
        "사용자 스크립트를 허용합니다. 추가할 때 Firefox가 물어보면 동의하세요.",
    "Ohne diesen Schalter passiert nichts.":
        "이 스위치가 없으면 아무 일도 일어나지 않습니다.",
    "Ordner wählen …":
        "폴더 선택 …",
    "Schalter im Browser umlegen":
        "브라우저의 스위치 켜기",
    "Schalter zeigen":
        "스위치 보기",
    "Schaut wieder in den Download-Ordner von Windows.":
        "다시 Windows의 다운로드 폴더를 확인합니다.",
    "Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt alle noch einmal.":
        "전에 설정한 적이 있나요? 그러면 스크립트는 새 매치만 저장합니다. ‘모든 매치 다시 저장’을 누르면 전부 다시 가져옵니다.",
    "Seite konnte nicht geöffnet werden: {error}":
        "페이지를 열 수 없습니다: {error}",
    "Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie.":
        "연속 기록은 이 데이터 없이도 Fog Scout가 셉니다. 정확한 숫자는 Dead by Daylight 통계 페이지에 있습니다. 브라우저가 이를 파일로 저장하면 Fog Scout가 읽습니다.",
    "Skript installieren":
        "스크립트 설치",
    "Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.":
        "파일이 도착하면 여기서 자동으로 이어집니다. Fog Scout가 몇 초마다 확인합니다.",
    "Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}":
        "브라우저가 다른 곳에 저장하나요? Fog Scout가 확인하는 폴더: {folder}",
    "Tampermonkey hinzufügen":
        "Tampermonkey 추가",
    "Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine Matches speichert.":
        "Tampermonkey는 브라우저 확장 프로그램입니다. 매치를 저장하는 작은 스크립트를 실행합니다.",
    "Tampermonkey öffnen":
        "Tampermonkey 열기",
    "Warten auf deine Matches":
        "매치를 기다리는 중",
    "Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.":
        "매치가 보일 때까지 기다립니다. 그러면 스크립트가 알아서 저장합니다.",
    "Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.":
        "게임이 끝난 뒤 계속하세요: Dead by Daylight가 실행 중일 때 Fog Scout는 페이지를 열지 않습니다.",
    "Welchen Browser benutzt du?":
        "어떤 브라우저를 사용하나요?",
    "Wieder der Download-Ordner":
        "다시 다운로드 폴더로",
    "Zum nächsten Schritt.":
        "다음 단계로 갑니다.",
    "Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.":
        "먼저 브라우저를 고르세요. 그러면 다음 방법이 여기에 나옵니다.",
    "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.":
        "안내를 엽니다: 처치, 탈출, 블러드포인트가 통계에 나올 때까지 단계별로 안내합니다.",
    "Zurück zu Schritt 3.":
        "3단계로 돌아갑니다.",
    "{name} ist da, lässt sich aber noch nicht lesen.":
        "{name} 파일이 있지만 아직 읽을 수 없습니다.",
    "{n} Matches gelesen, davon {new} neu.":
        "매치 {n}개를 읽었습니다. 그중 {new}개가 새 매치입니다.",
    "{n} Matches gelesen. Alle waren schon bekannt.":
        "매치 {n}개를 읽었습니다. 모두 이미 알고 있던 매치입니다.",
    "Öffnet die Hilfe auf tampermonkey.net in deinem Browser.":
        "브라우저에서 tampermonkey.net의 도움말을 엽니다.",
    "Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.":
        "통계 페이지를 엽니다. 스크립트가 최근 매치 30개를 다시 저장합니다.",
    "Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.":
        "다른 브라우저가 열리면 주소를 사용하는 브라우저에 복사하세요.",
    "Öffnet stats.deadbydaylight.com in deinem Browser.":
        "브라우저에서 stats.deadbydaylight.com을 엽니다.",
    "Öffnet tampermonkey.net in deinem Browser.":
        "브라우저에서 tampermonkey.net을 엽니다.",
    "„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“.":
        "사용자 스크립트를 허용하는 스위치(영어로 ‘Allow User Scripts’)를 켭니다.",
    "„Stats-Seite öffnen“ klicken und dich dort anmelden.":
        "‘통계 페이지 열기’를 클릭하고 로그인합니다.",
    "„Tampermonkey öffnen“ klicken.":
        "‘Tampermonkey 열기’를 클릭합니다.",
    "„Skript installieren“ klicken.":
        "‘스크립트 설치’를 클릭합니다.",
    "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.":
        "매치 데이터 설정을 단계별로 안내합니다. 어디까지 했는지 기억합니다.",
    'Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.':
        '애드온: 선택한 살인마의 모든 애드온. Haste, Hindered, Mangled 또는 행동 속도 효과가 있는 것만 계산합니다. 능력 자체는 선택한 애드온이 강화하는 경우에만 반영됩니다.',
    # FSC-0115: the calculator's page
    "Reparieren":
        "수리",
    "Heilen":
        "치료",
    "Bewegung":
        "이동",
    "Vaults":
        "넘기",
    "Totems, Tore":
        "토템, 탈출구",
    "Am Haken":
        "갈고리",
    "Angriffe":
        "공격",
    "Ein Generator, alle zusammen":
        "발전기 1대, 모두 함께",
    "wirkt hier nicht":
        "여기서는 효과 없음",
    "nicht berechnet":
        "계산 안 함",
    "kein Einfluss":
        "영향 없음",
    "Keine Perks":
        "퍽 없음",
    "Items und Add-ons":
        "아이템과 애드온",
    "Kicks des Killers":
        "살인마의 걷어차기",
    "Add-ons des Killers":
        "살인마의 애드온",
    "Dein Ergebnis":
        "내 결과",
    "Was die grosse Zahl zeigt":
        "큰 숫자가 나타내는 값",
    "Gespeicherter Build":
        "저장된 빌드",
    "Name des Builds":
        "빌드 이름",
    "Gespeichert: {name}":
        "저장됨: {name}",
    "Build löschen":
        "빌드 삭제",
    "„{name}“ aus den gespeicherten Builds löschen?":
        "저장된 빌드에서 '{name}'을(를) 삭제할까요?",
    "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – darum können sich die Zahlen unterscheiden.":
        "막대는 차례대로 더해집니다. “무엇이 가장 큰 영향을 주나요?”는 그 하나만 뺐을 때의 차이를 보여 주므로 숫자가 다를 수 있습니다.",
    "Was bringt am meisten?":
        "무엇이 가장 큰 영향을 주나요?",
    "Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.":
        "아직 선택한 것이 없습니다. 빌드에 넣은 항목이 효과 순으로 여기에 표시됩니다.",
    "Meine Builds":
        "내 빌드",
    "Letztes Loadout übernehmen":
        "마지막 로드아웃 사용",
    "So kommt die Zeit zustande":
        "시간의 구성",
    "So kommt das Tempo zustande":
        "속도의 구성",
    "Für alle":
        "모두에게 넣기",
    "Great Checks":
        "대성공",
    "Verfehlt":
        "실패",
    "Kicks je Generator":
        "발전기당 걷어차기",
    "Weg nach Kick":
        "걷어찬 뒤 이탈",
    "Laufweg":
        "이동 시간",
    "Alle Ergebnisse":
        "모든 결과",
    "In die gewählte Karte laden":
        "선택한 카드에 불러오기",
    "In dieser Karte ist noch nichts gewählt.":
        "이 카드에는 아직 선택한 것이 없습니다.",
    "Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.":
        "빌드는 최대 {n}개까지 저장할 수 있습니다. 먼저 하나를 삭제하세요.",
    "Geladen: {name}":
        "불러옴: {name}",
    "Gelöscht: {name}":
        "삭제됨: {name}",
    "fünf, alle zusammen":
        "5대, 모두 함께",
    "ein Generator, alle":
        "1대, 모두 함께",
    "fünf, jeder allein":
        "5대, 각자 혼자",
    "Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.":
        "기본값이 없어 여기에는 구성할 내용이 없습니다.",
    "Perk für {who}, Platz {n}":
        "{who}의 퍽, {n}번 칸",
    "Add-on für {who}, Platz {n}":
        "{who}의 애드온, {n}번 칸",
    "Item für {who}":
        "{who}의 아이템",
    "Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.":
        "먼저 위에서 살인마를 선택하면 애드온이 여기에 표시됩니다.",
    "Zuerst ein Item wählen – seine Add-ons stehen dann hier.":
        "먼저 아이템을 선택하면 애드온이 여기에 표시됩니다.",
    "Für dieses Item gibt es keine Add-ons.":
        "이 아이템에는 애드온이 없습니다.",
    "Rechnet mit {n} % Great Skill Checks.":
        "대성공 기술 검사 {n} %로 계산합니다.",
    "der Killer kostet":
        "살인마로 인한 손실",
    "Killer wählen":
        "살인마 선택",
    "Spart {t} bei „{what}“.":
        "'{what}'에서 {t} 단축됩니다.",
    "Kostet {t} bei „{what}“.":
        "'{what}'에서 {t} 늘어납니다.",
    "Ändert „{what}“ um {t}.":
        "'{what}'이(가) {t} 바뀝니다.",
    "Zählt hier mit, ändert mit diesen Builds aber nichts.":
        "여기에 포함되지만 이 빌드에서는 아무 변화가 없습니다.",
    "Tokens: {names}":
        "토큰: {names}",
    "Build speichern":
        "빌드 저장",
    "Vergleich merken":
        "비교용으로 기억",
    "Perks":
        "퍽",
    "Items":
        "아이템",
    "Auf ein Feld klicken: hier steht, was es bringt.":
        "타일을 클릭하면 그 효과가 여기에 표시됩니다.",
    "Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich.":
        "이 결과가 아니라 다른 영역에 영향을 줍니다.",
    "Ohne berechenbare Wirkung.":
        "계산할 수 있는 효과가 없습니다.",
    "sortiert nach Wirkung auf dein Ergebnis":
        "결과에 미치는 효과 순",
    "An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird.":
        "켬: 결과를 바꾸는 것만. 끔: 여기서 효과가 없거나 계산하지 않는 것까지 모두.",
    "Auswahl":
        "선택",
    "leer":
        "비어 있음",
    "Nichts gefunden.":
        "찾은 항목이 없습니다.",
    "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen nur auf diesem PC.":
        "저장된 빌드를 표시하거나 숨깁니다: 불러오기, 삭제, 다음 빌드의 이름 지정. 이 PC에만 저장됩니다.",
    "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten Match-Daten in den Rechner.":
        "가져온 매치 데이터 중 최신 매치의 퍽, 아이템 또는 살인마, 애드온을 계산기에 넣습니다.",
    "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem Inhalt. Derselbe Name ersetzt den alten Stand.":
        "선택한 카드의 빌드를 '내 빌드'에 입력한 이름으로 저장합니다. 이름이 없으면 내용으로 정합니다. 같은 이름은 이전 것을 대체합니다.",
    "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte des Killers.":
        "저장된 빌드를 선택한 카드에 넣습니다. 살인마 빌드는 항상 살인마 카드에 들어갑니다.",
    "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.":
        "저장된 빌드를 목록에서 삭제합니다. 카드의 내용은 그대로 유지됩니다.",
    "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.":
        "현재 선택(빌드와 가정)을 빌드 A로 기억합니다. 이후 위쪽과 표에서 바꾸는 모든 것 옆에 표시되어 두 빌드를 비교할 수 있습니다.",
    "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu bleibt gemerkt.":
        "빌드와 살인마가 결과를 어떻게 바꾸는지 단계별로 보여 줍니다. 펼침/접힘 상태는 기억됩니다.",
    "Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf das Feld.":
        "표시된 것을 선택한 칸에 넣습니다. 타일을 두 번 클릭해도 됩니다.",
    "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. Ein Item ersetzt das bisherige.":
        "아직 갖고 있지 않고 빈 칸이 있는 팀의 모든 생존자에게 표시된 것을 넣습니다. 아이템은 기존 것을 대체합니다.",
    "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.":
        "선택한 칸을 비웁니다. 칸을 오른쪽 클릭하거나 Del 키를 눌러도 됩니다.",
    "Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.":
        "선택한 카드의 빌드(퍽, 아이템, 애드온)를 팀의 모든 생존자에게 적용합니다.",
    # FSC-0100: OBS einrichten
    "Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und Passwort hier eintragen.":
        "직접 하려면: OBS의 도구 → WebSocket 서버 설정에서 서버를 켜고 포트와 비밀번호를 여기에 입력하세요.",
    "Bitte OBS schliessen. Danach geht es von selbst weiter.":
        "OBS를 닫아 주세요. 그다음은 자동으로 진행됩니다.",
    "Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst.":
        "이제 OBS를 열어 주세요. Fog Scout가 자동으로 연결합니다.",
    "OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen.":
        "OBS가 응답하지 않습니다. OBS를 닫았다가 다시 열어 주세요.",
    "OBS ist verbunden. Port und Passwort sind übernommen.":
        "OBS에 연결되었습니다. 포트와 비밀번호를 가져왔습니다.",
    "Fog Scout läuft als Administrator und ändert dann nichts an OBS.":
        "Fog Scout가 관리자 권한으로 실행 중이므로 OBS 설정을 변경하지 않습니다.",
    "OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com.":
        "OBS를 찾을 수 없습니다. obsproject.com에서 무료로 받을 수 있습니다.",
    "Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann.":
        "사용 중인 OBS는 포터블 버전이라 Fog Scout가 설정할 수 없습니다.",
    "Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit steuern, darum schaltet Fog Scout ihn nicht ein.":
        "OBS의 WebSocket 서버가 비밀번호 없이 설정되어 있습니다. 네트워크의 다른 기기가 OBS를 조작할 수 있으므로 Fog Scout는 서버를 켜지 않습니다.",
    "Fog Scout kann die Einstellungen von OBS nicht sicher ändern.":
        "Fog Scout가 OBS 설정을 안전하게 변경할 수 없습니다.",
    "Zu lange auf OBS gewartet. Versuche es noch einmal.":
        "OBS를 너무 오래 기다렸습니다. 다시 시도해 주세요.",
    "Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen.":
        "그동안 포트나 비밀번호가 직접 변경되어 아무것도 가져오지 않았습니다.",
    "Der WebSocket-Server in OBS ist schon eingeschaltet.":
        "OBS의 WebSocket 서버는 이미 켜져 있습니다.",
    # the page "Einstellungen" (FSC-0118)
    "Zeigt oder verbirgt die Karte.": "맵을 표시하거나 숨깁니다.",
    "Nächste Fassung derselben Map.": "같은 맵의 다음 버전.",
    "Karte im Spiel mit der Maus ziehen.": "게임에서 마우스로 맵을 옮깁니다.",
    "Dreht um 90 Grad.": "90도 회전합니다.",
    "Bei Maps mit mehreren Etagen.": "여러 층이 있는 맵용.",
    "Sucht den Map-Namen sofort.": "맵 이름을 바로 찾습니다.",
    "Nimmt die Karte weg und sucht neu.": "맵을 치우고 다시 찾습니다.",
    "Zählt für deine Serie.": "연승에 포함됩니다.",
    "Beendet deine Serie.": "연승이 끝납니다.",
    "Speichert zugleich den Sofort-Clip.": "즉석 클립도 함께 저장합니다.",
    "Auch ausserhalb einer Runde.": "라운드 밖에서도 됩니다.",
    "Stoppt alle vier.": "네 개 모두 멈춥니다.",
    "Du wechselst zwischen Killer und Survivor.": "살인마와 생존자를 바꿉니다.",
    "So sieht Fog Scout aus.": "Fog Scout의 모습입니다.",
    "Was beim Anmelden und Minimieren geschieht.": "로그인하고 최소화할 때의 동작입니다.",
    "Sicherung": "백업",
    "Damit nichts verloren geht.": "아무것도 잃지 않도록.",
    "Fog Scout fragt vorher nach.": "Fog Scout가 먼저 묻습니다.",
    "Im Match": "매치 중",
    "Was Fog Scout vom Bildschirm liest.": "Fog Scout가 화면에서 읽는 것입니다.",
    "Sprache im Spiel": "게임 언어",
    "Map-Namen": "맵 이름",
    "Selten nötig.": "거의 필요 없습니다.",
    "Nach der Runde": "라운드 후",
    "Beginn und Ende": "시작과 끝",
    "Bild und Ton": "화면과 소리",
    "Was im Video zu sehen und zu hören ist.": "영상에서 보이고 들리는 것입니다.",
    "Mehr mit OBS": "OBS로 더 하기",
    "Von stats.deadbydaylight.com.": "stats.deadbydaylight.com에서.",
    "Runden, die nicht als normale zählen.": "일반 라운드로 치지 않는 라운드입니다.",
    "Dienste": "서비스",
    "Jeder ist freiwillig. Fog Scout läuft auch ohne.": "모두 선택 사항입니다. 없어도 Fog Scout는 작동합니다.",
    "Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken.": "게임에서도 작동합니다. 바꾸려면 키를 클릭하고 새 키를 누르세요.",
    "Pop-up": "팝업",
    "Ganze Platte": "드라이브 전체",
    "Sprache / Language": "언어 / Language",
    "Für Fog Scout. Die Sprache im Spiel steht unter Erkennung.": "Fog Scout용입니다. 게임 언어는 ‘인식’에 있습니다.",
    "Hell, dunkel oder fast schwarz für OLED-Bildschirme.": "밝게, 어둡게 또는 OLED 화면용 거의 검은색.",
    "Für Schalter, Knöpfe und Markierungen.": "스위치, 버튼, 강조 표시에 쓰입니다.",
    "Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe.": "짙은 녹색 바탕, 종이 같은 밝은 글자, 호박색 강조.",
    "Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel.": "Fog Scout의 모든 페이지용이며 게임 속 오버레이에는 적용되지 않습니다.",
    "Anordnung": "배치",
    "Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge.": "페이지, 탭, 상자를 원래 순서로 되돌립니다.",
    "Startet nach der Anmeldung und wartet unten rechts bei der Uhr.": "로그인 후 시작해 오른쪽 아래 시계 옆에서 기다립니다.",
    "Beim Minimieren zur Uhr": "시계 옆으로 최소화",
    "Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es zurück.":
        "창이 작업 표시줄에서 사라집니다. 아이콘을 두 번 클릭하면 돌아옵니다.",
    "Führt noch einmal Schritt für Schritt durch das Wichtigste.": "가장 중요한 것을 다시 단계별로 안내합니다.",
    "Version": "버전",
    "Fragt GitHub, nur bei diesem Klick.": "클릭할 때만 GitHub에 확인합니다.",
    "Neue Version": "새 버전",
    "Installiert wird nie, solange DBD läuft.": "DBD가 실행 중이면 절대 설치하지 않습니다.",
    "Updates beim Start holen": "시작할 때 업데이트 받기",
    "Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben.": "바로 가기로 시작할 때만. 직접 수정한 내용은 덮어쓰지 않습니다.",
    "Tägliche Kopie": "매일 사본",
    "Runden und Match-Daten, jeweils die letzten 14 Stände.": "라운드와 매치 데이터, 각각 최근 14개.",
    "Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen.":
        "라운드, 매치 데이터, 설정, 내 맵을 한 파일로. 녹화는 제외됩니다.",
    "In eine Datei speichern oder aus einer Datei laden.": "파일로 저장하거나 파일에서 불러옵니다.",
    "Ordner": "폴더",
    "Deine Daten und die mitgelieferten Karten im Explorer.": "내 데이터와 기본 제공 맵을 탐색기에서 엽니다.",
    "Fragt vorher nach und legt eine Kopie an.": "먼저 묻고 사본을 만듭니다.",
    "Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog Scout neu.":
        "라운드, 매치 데이터, 내 그림과 메모는 남습니다. 이후 Fog Scout가 다시 시작됩니다.",
    "Map automatisch erkennen": "맵 자동 인식",
    "Die passende Karte erscheint, sobald der Map-Name im Spiel steht.": "게임에 맵 이름이 나오면 맞는 맵이 나타납니다.",
    "Nach der Runde ausblenden": "라운드 후 숨기기",
    "Auch in der Lobby, beim Laden und wenn DBD zu ist.": "로비, 로딩 중, DBD가 꺼졌을 때도 숨깁니다.",
    "In Menüs ausblenden": "메뉴에서 숨기기",
    "Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc.": "게임에 마우스 포인터가 보이는 동안, 예를 들어 Esc.",
    "Punkte mitzählen": "점수 세기",
    "Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde.": "오른쪽 위 점수를 세어 분류별로 라운드에 저장합니다.",
    "Ergebnis mitschreiben": "결과 기록",
    "Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind.": "공식 데이터가 올 때까지 누가 탈출했는지 기억합니다.",
    "Sprachen im Spiel": "게임 속 언어",
    "In welchen Sprachen Fog Scout Map-Namen sucht.": "Fog Scout가 맵 이름을 찾는 언어입니다.",
    "Sprache selbst erkennen": "언어 자동 인식",
    "Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu.": "게임이 다른 언어면 저절로 추가됩니다.",
    "Auch erkennen, wenn etwas über DBD liegt": "DBD가 가려져도 인식",
    "Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist.": "예를 들어 브라우저 창. DBD가 배경에 있을 때만.",
    "Wie oft nachsehen": "확인 빈도",
    "Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung.": "자주 볼수록 맵을 조금 더 빨리 찾지만 성능을 더 씁니다.",
    "Verdecktes Fenster, wie oft nachgesehen wird": "가려진 창 확인 빈도",
    "Mit Ton, damit du in der Wartezeit etwas anderes tun kannst.": "소리가 나므로 기다리는 동안 다른 일을 할 수 있습니다.",
    "READY nicht vergessen": "준비 잊지 않기",
    "Wenn der Countdown abläuft und du noch nicht bereit bist.": "카운트다운이 끝나 가는데 아직 준비하지 않았을 때.",
    "Runde ohne Blutpunkte": "블러드포인트 없는 라운드",
    "Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht.": "라운드 후에도 수가 같으면 아마 한도에 도달한 것입니다.",
    "Eine Minute nach Beginn stand noch kein Map-Name im Bild.": "시작 1분 뒤에도 화면에 맵 이름이 없었습니다.",
    "Bilanz der Sitzung": "세션 기록",
    "Runden, Spielzeit und Kills, sobald du DBD beendest.": "DBD를 닫으면 라운드, 플레이 시간, 처치 수를 보여 줍니다.",
    "Match-Daten holen": "매치 데이터 가져오기",
    "Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind.": "통계 페이지와 동기화되지 않은 라운드가 많을 때.",
    "Match-Daten eingelesen": "매치 데이터 읽음",
    "Wie viele Matches dazukamen und dass die Datei gelöscht ist.": "추가된 매치 수와 파일이 삭제되었다는 것.",
    "Nur wenn DBD im Hintergrund ist": "DBD가 배경에 있을 때만",
    "Solange du im Spiel bist, bleibt es still.": "게임을 하는 동안에는 조용합니다.",
    "Meldung ausprobieren": "알림 시험",
    "Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows.":
        "게임 중에는 오른쪽 아래에 별도 창이, 그 외에는 Windows 알림이 나타납니다.",
    "Aufnehmen mit": "녹화 도구",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm.":
        "OBS는 선택이 더 많고, Fog Scout는 다른 프로그램이 필요 없습니다.",
    "Startet und stoppt von selbst.": "저절로 시작하고 멈춥니다.",
    "Ordner für Aufnahmen": "녹화 폴더",
    "Ist er voll, gehen die ältesten Aufnahmen zuerst.": "가득 차면 오래된 녹화부터 지웁니다.",
    "Schon beim Laden beginnen": "로딩 때부터 시작",
    "Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm.": "라운드 시작이 확실히 담기고 로딩 화면도 함께 담깁니다.",
    "Nach dem Ende weiter aufnehmen": "끝난 뒤에도 계속 녹화",
    "So ist das Ergebnis noch zu sehen.": "결과까지 볼 수 있습니다.",
    "Sekunden davor mitspeichern": "직전 몇 초도 저장",
    "Nimmt mit, was kurz vor der Aufnahme war.": "녹화 직전의 내용도 포함합니다.",
    "Nur das DBD-Fenster": "DBD 창만",
    "Ohne Discord, Benachrichtigungen und andere Fenster.": "Discord, 알림, 다른 창은 빠집니다.",
    "Overlay ins Video": "영상에 오버레이 넣기",
    "Wähle, was davon im Video zu sehen ist.": "영상에 보일 부분을 고르세요.",
    "Stellt OBS ein, sobald DBD startet.": "DBD가 시작되면 OBS를 설정합니다.",
    "Sofort-Clip mit F8": "F8로 즉석 클립",
    "Speichert die letzten Sekunden als eigenes Video.": "마지막 몇 초를 별도 영상으로 저장합니다.",
    "Editor-Projekte von selbst speichern": "편집기 프로젝트 자동 저장",
    "Ausgeschaltet speichert nur Strg+S.": "끄면 Ctrl+S로만 저장합니다.",
    "Farming-Runden getrennt ablegen": "파밍 라운드 따로 두기",
    "Behaltene Aufnahmen und solche mit einer Marke bleiben.": "보관한 녹화와 표시가 있는 녹화는 남습니다.",
    "OBS mit DBD starten": "DBD와 함께 OBS 시작",
    "Falls es noch nicht läuft. OBS öffnet sich minimiert.": "아직 실행 중이 아니면. OBS는 최소화된 상태로 열립니다.",
    "Zwischenspeicher nur beim Spielen": "플레이할 때만 리플레이 버퍼",
    "Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn.":
        "DBD와 함께 OBS 리플레이 버퍼를 시작하고 끝나면 멈춥니다. F8에 필요합니다.",
    "Szene mit dem Spiel wechseln": "게임에 맞춰 장면 전환",
    "Zum Beispiel mit Kamera in der Lobby und ohne im Match.": "예를 들어 로비에서는 카메라를 켜고 매치에서는 끕니다.",
    "Zugang zu OBS": "OBS 접근",
    "OBS mitstarten, Zwischenspeicher, Szenen wechseln": "OBS 함께 시작, 리플레이 버퍼, 장면 전환",
    "Abgleich": "동기화",
    "Stats-Seite nach dem Spielen öffnen": "플레이 후 통계 페이지 열기",
    "Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels.":
        "DBD를 닫으면 최근 30매치를 가져옵니다. 게임 중에는 절대 하지 않습니다.",
    "Im Browser einrichten": "브라우저에서 설정",
    "Einmal nötig, damit die Seite deine Matches speichert.": "페이지가 매치를 저장하도록 한 번만 필요합니다.",
    "Ohne Crossplay ist Farming": "크로스플레이가 꺼지면 파밍",
    "Runden, bei denen Crossplay in der Lobby aus war.": "로비에서 크로스플레이가 꺼져 있던 라운드.",
    "Alle Runden auf diesem Server": "이 서버의 모든 라운드",
    "Zählen ebenfalls als Farming.": "이것도 파밍으로 칩니다.",
    "Farming-Gegner": "파밍 상대",
    "Rechtsklick auf einen Charakter unter Statistik › Gegner.": "통계 › 상대에서 캐릭터를 오른쪽 클릭하세요.",
    "Alle Matches neu holen": "모든 매치 다시 가져오기",
    "Die letzten 30, zum Beispiel nach einer Neuinstallation.": "최근 30개, 예를 들어 새로 설치한 뒤.",
    "Für die Fehlersuche: nur Feldnamen, keine Werte.": "문제 해결용: 필드 이름만 있고 값은 없습니다.",
    "Neu holen, Aufbau speichern": "다시 가져오기, 구조 저장",
    "Nimmt deine Runden auf.": "라운드를 녹화합니다.",
    "Zeigt in der Musikkarte, was als Nächstes kommt.": "음악 카드에 다음 곡을 보여 줍니다.",
    "Lädt deine Clips hoch, Runden nur auf Wunsch.": "클립을 올리고, 라운드는 원할 때만 올립니다.",
    "Hilft in der Suche und in den Editoren, nur auf deinen Klick.": "검색과 편집기에서 도와줍니다. 클릭할 때만.",
    "Spielserver": "게임 서버",
    "Welche Regionen DBD für dich nehmen darf, mit Ping.": "DBD가 사용할 수 있는 지역과 핑.",
    "Alle Tasten zurücksetzen": "모든 키 초기화",
    "Setzt alle auf die Belegung vom ersten Start.": "모두 처음 시작할 때의 키로 되돌립니다.",
    "Fragen und Ideen": "질문과 아이디어",
    "Starten": "시작",
    "Jetzt suchen": "지금 확인",
    "Sichern …": "백업 …",
    "Wiederherstellen …": "복원 …",
    "Importieren …": "가져오기 …",
    "Daten öffnen": "데이터 열기",
    "Karten öffnen": "맵 열기",
    "Löschen …": "삭제 …",
    "Zurücksetzen …": "초기화 …",
    "{n} pro Sekunde": "초당 {n}회",
    "Testen": "시험",
    "Ändern …": "변경 …",
    "Skript kopieren": "스크립트 복사",
    "Öffnen": "열기",
    "Meldungen": "알림",
    "Mit der Runde zu einer Datei verbinden": "라운드와 한 파일로 합치기",
    "Sonst liegt der Anfang als eigene Datei daneben.": "그렇지 않으면 앞부분이 별도 파일로 옆에 놓입니다.",
    "Im Video zeigen": "영상에 표시",
    "Aufnehmen": "녹음",
    "Jede Quelle auf eigener Tonspur": "소스마다 별도 트랙",
    "So kannst du später im Clip-Editor zum Beispiel Discord ausschalten.": "나중에 클립 편집기에서 예를 들어 Discord를 끌 수 있습니다.",
    "Kurze Meldung zeigen": "짧은 알림 표시",
    "Unten rechts, auch im Spiel, ohne Ton.": "오른쪽 아래, 게임 중에도, 소리 없이.",
    "Zugang": "접근",
    "„Als nächstes“ zeigen": "‘다음 곡’ 표시",
    "Unter oder neben dem laufenden Lied.": "현재 곡의 아래나 옆에.",
    "Einmal einrichten": "한 번만 설정",
    "Clips von selbst hochladen": "클립 자동 업로드",
    "Wer sie sehen darf": "볼 수 있는 사람",
    "In Playlists einsortieren": "재생목록에 넣기",
    "Danach einmal neu verbinden.": "이후 한 번 다시 연결하세요.",
    "Dienst": "서비스",
    "Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten.": "각각 자체 키, 모델, 비용이 있습니다.",
    "Fragen in der Suche": "검색에서 질문",
    "Fragen zur Statistik": "통계에 대한 질문",
    "Vorschläge im Clip-Editor": "클립 편집기의 제안",
    "Dabei Standbilder mitschicken": "정지 이미지도 함께 보내기",
    "Vorschläge im Bild-Editor": "이미지 편집기의 제안",
    "Was gesendet wird": "전송되는 내용",
    "Kosten": "비용",
    "Alle im Gespräch müssen mit der Aufnahme einverstanden sein.": "대화에 참여한 모두가 녹음에 동의해야 합니다.",
    "In Lobby und Menü": "로비와 메뉴",
    "Dashboard öffnen": "대시보드 열기",
    "Trennen": "연결 끊기",
    "Datei laden …": "파일 불러오기 …",
    "Schlüssel (API-Key)": "키(API key)",
    "Übriger PC-Ton": "그 밖의 PC 소리",
    "Alles zusammen": "모두 함께",
    "Ein": "켜기",
    "heute": "오늘",
    "nichts": "없음",
    "gestern": "어제",
    "{n} von {total} Meldungen sind ein.": "알림 {total}개 중 {n}개가 켜져 있습니다.",
    "Kostenlos und offen, ein Fan-Projekt.": "무료 공개 팬 프로젝트입니다.",
    "{used} belegt, {free} frei. Voll? Dann gehen die ältesten.": "{used} 사용, {free} 남음. 가득 차면 오래된 것부터 지웁니다.",
    "zuletzt {day}": "마지막: {day}",
    "keine": "없음",
    "ein": "켜짐",
    "Maps werden von selbst erkannt.": "맵을 자동으로 인식합니다.",
    "Maps werden nicht von selbst erkannt.": "맵을 자동으로 인식하지 않습니다.",
    "{n} fehlen": "{n}개 남음",
    "{n} offen": "미정 {n}",
    "Noch keine offiziellen Match-Daten.": "아직 공식 매치 데이터가 없습니다.",
    "{n} von {total} Diensten verbunden, Spielserver: {words}.": "서비스 {total}개 중 {n}개 연결됨, 게임 서버: {words}.",
    "{n} von {total} Diensten verbunden.": "서비스 {total}개 중 {n}개 연결됨.",
    "{n} von {total} Hotkeys belegt, keiner doppelt.": "단축키 {total}개 중 {n}개 지정됨, 중복 없음.",
    "{n} von {total} Hotkeys belegt, {double} doppelt.": "단축키 {total}개 중 {n}개 지정됨, {double}개 중복.",
    "Letzte Aufnahme": "마지막 녹화",
    "alles abgeglichen": "모두 동기화됨",
    "{n} Runden seit dem letzten Abgleich.": "마지막 동기화 후 {n}라운드.",
    "Alle Runden sind abgeglichen.": "모든 라운드가 동기화되었습니다.",
    "Ohne": "없음",
    "Belegt": "지정됨",
    "Ohne Taste": "키 없음",
    "Doppelt": "중복",
    "Nur solange DBD vorne ist": "DBD가 앞에 있을 때만",
    "Mehr dazu": "자세히",
    "Zuklappen": "접기",
    "{n} geändert": "{n}개 변경됨",
    "In Einstellungen suchen": "설정에서 검색",
    "Zeigt nur, was du anders eingestellt hast als beim ersten Start": "처음 시작과 다르게 설정한 것만 보여 줍니다",
    "Weitere zeigen": "더 보기",
    "Suche": "검색",
    "Geändert": "변경됨",
    "{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.": "설정 {n}개, 왼쪽을 클릭하면 영역이 다시 열립니다.",
    "Wofür": "용도",
    "Zustand": "상태",
    "Auf Standard: {value}": "기본값으로: {value}",
    "Deine Belegung": "내 키 배치",
    "Alles wie beim ersten Start.": "모두 처음 시작할 때와 같습니다.",
    "Noch keine Aufnahme. Die nächste erscheint hier.": "아직 녹화가 없습니다. 다음 녹화가 여기에 나타납니다.",
    "Stand": "현황",
    "Anders als beim ersten Start": "처음 시작과 다른 점",
    "Runde": "라운드",
    # the page "Einstellungen" (FSC-0118)
    "Programmstart": "시작",
    "Runden werden nicht aufgenommen.": "라운드를 녹화하지 않습니다.",
    "Jede Runde wird mit {name} aufgenommen, {size} frei.": "모든 라운드를 {name}(으)로 녹화합니다. {size} 남음.",
    "Jede Runde wird mit {name} aufgenommen.": "모든 라운드를 {name}(으)로 녹화합니다.",
    "Fog Scout {version}, letzte Sicherung {day}.": "Fog Scout {version}, 마지막 백업: {day}.",
    "Fog Scout {version}, noch keine Sicherung.": "Fog Scout {version}, 아직 백업이 없습니다.",
    # FSC-0097: one rule for every streak
    "Serie {n}":
        "연승 {n}",
    "{n} vom Bildschirm oder von Hand":
        "화면 또는 직접 {n}",
    "keine Killer-Runden mit Ergebnis":
        "결과가 있는 살인마 라운드 없음",
    "keine Survivor-Runden mit Ergebnis":
        "결과가 있는 생존자 라운드 없음",
    "zählt nicht (von Hand)":
        "집계 안 함(직접)",
    "wahrscheinlich {result}":
        "아마 {result}",
    "{result} (laut Ergebnis)":
        "{result}(결과 화면 기준)",
    # FSC-0097: the overview asks for an unclear result
    "1 Runde braucht dein Ergebnis":
        "1라운드의 결과를 알려 주세요",
    "{n} Runden brauchen dein Ergebnis":
        "{n}라운드의 결과를 알려 주세요",
    "Alle ansehen":
        "모두 보기",
    "Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden.":
        "이 라운드는 어떤 연승에도 집계되지 않습니다. 통계 → 최근 라운드에서 바꿀 수 있습니다.",
    "Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken.":
        "결과를 저장하지 못했습니다. 파일이 잠겨 있습니다. 다시 클릭하세요.",
    "Ergebnis unbekannt":
        "결과 알 수 없음",
    "Letzte Antwort zurückgenommen.":
        "마지막 답변을 취소했습니다.",
    "Nein, gewonnen":
        "아니요, 승리",
    "Nein, verloren":
        "아니요, 패배",
    "Nicht zählen":
        "집계 안 함",
    "Nimmt deine letzte Antwort zurück: {round}":
        "마지막 답변을 취소합니다: {round}",
    "Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden.":
        "미정인 라운드를 모두 통계 → 최근 라운드에서 선택해 보여 줍니다.",
    "Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt.":
        "통계 페이지에 나올 때까지 연승에서 승리로 집계합니다.",
    "Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt.":
        "통계 페이지에 나올 때까지 연승에서 패배로 집계합니다.",
    "als gewonnen gezählt":
        "승리로 집계됨",
    "als verloren gezählt":
        "패배로 집계됨",
    "wird nicht gezählt":
        "집계 안 함",
    "gewonnen":
        "승리",
    "verloren":
        "패배",
    "noch {n} offen":
        "미정 {n}개 더",
    # FSC-0100: der Knopf
    "OBS einrichten":
        "OBS 설정",
    "obsproject.com öffnen":
        "obsproject.com 열기",
    "Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. Nur auf deinen Klick.":
        "OBS의 WebSocket 서버를 켜고 포트와 비밀번호를 가져옵니다. 클릭할 때만 실행됩니다.",
    "Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal geschlossen sein.":
        "Fog Scout가 OBS의 WebSocket 서버를 켜고 포트와 비밀번호를 가져옵니다. 이를 위해 OBS를 한 번 닫아야 합니다.",
    "Hört auf zu warten. Deine bisherigen Werte bleiben.":
        "대기를 중단합니다. 이전 값은 그대로 유지됩니다.",
    "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.":
        "브라우저에서 OBS 다운로드 페이지를 엽니다. Fog Scout는 아무것도 내려받거나 설치하지 않습니다.",
    # FSC-0100: kurze Pause
    "Einen Moment …":
        "잠시만 기다려 주세요 …",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken.":
        "브라우저에 Tampermonkey 탭이 열립니다. 거기서 ‘설치’를 클릭합니다.",
    "Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 oder 3.":
        "브라우저에 글자만 보이나요? Tampermonkey가 없거나 스위치가 꺼져 있습니다. 2단계나 3단계로 돌아가세요.",
    "Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.":
        "잘 안 되거나 다른 브라우저가 열리나요? 그러면 ‘스크립트 복사’를 사용하세요.",
    "Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.":
        "그런 다음 Tampermonkey에서 이전 스크립트 “DbD Map Scout – match export”를 삭제하세요. 그대로 두면 둘 다 저장합니다.",
    "Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.":
        "페이지를 열 수 없습니다. ‘스크립트 복사’를 사용하세요.",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.":
        "Fog Scout의 GitHub 페이지에 있는 스크립트를 브라우저에서 엽니다.",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter Einstellungen → Match-Daten hilft weiter.":
        "브라우저에 Tampermonkey 탭이 열립니다. 거기서 ‘설치’를 클릭합니다. 글자만 보이면 Tampermonkey가 없거나 사용자 스크립트 스위치가 꺼져 있습니다. 설정 → 매치 데이터의 안내를 참고하세요.",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet sich nichts.":
        "Fog Scout의 GitHub 페이지에 있는 스크립트를 브라우저에서 엽니다. 그러면 Tampermonkey가 설치할지 묻습니다. Fog Scout가 직접 다운로드하지는 않습니다. DBD가 실행 중일 때는 아무것도 열리지 않습니다.",
    "Eine Station zurück (Pfeil nach links).":
        "한 단계 뒤로 갑니다(왼쪽 화살표).",
    "Weiter (Eingabe oder Pfeil nach rechts).":
        "다음(Enter 또는 오른쪽 화살표).",
    "Beendet die Einführung (Esc).":
        "소개를 끝냅니다(Esc).",
    "Einführung geschlossen: Fehler an der Station {name}":
        "소개를 닫았습니다: {name} 단계에서 오류",
    "Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.":
        "소개: {name} 단계의 대상을 찾지 못했습니다. 카드는 가운데에 표시됩니다.",
    "Willkommen bei Fog Scout":
        "Fog Scout에 오신 것을 환영합니다",
    "In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts.":
        "약 2분 동안 이 프로그램이 해 주는 일을 보여 드립니다. 설정은 바뀌지 않습니다.",
    "Los geht’s":
        "시작하기",
    "Das meiste passiert von selbst":
        "대부분 저절로 됩니다",
    "Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder aus. Hier siehst du, was gerade läuft.":
        "DBD를 시작하기만 하면 됩니다. Fog Scout가 맵을 인식해 게임 속에 맵 이미지를 보여 주고, 라운드가 끝나면 숨깁니다. 지금 상태는 여기에서 볼 수 있습니다.",
    "Du bestimmst, was im Spiel erscheint":
        "게임에 무엇을 보일지 직접 정합니다",
    "In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben willst.":
        "이 줄에서 요소를 켜고 끕니다. ‘배치’를 누르면 원하는 곳으로 옮길 수 있습니다.",
    "Alle Karten zum Nachschauen":
        "모든 맵을 언제든 확인",
    "Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene Kartenbilder hinzufügen.":
        "맵을 클릭하면 크게 열립니다. 즐겨찾기에 넣고, 메모를 쓰고, 직접 만든 맵 이미지를 추가할 수 있습니다.",
    "Starke Szene? Drück {key}":
        "멋진 장면인가요? {key} 키를 누르세요",
    "{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. {recording}":
        "{key} 키는 녹화에서 그 위치를 표시하고, 원하면 마지막 몇 초를 바로 클립으로 저장합니다. {recording}",
    "Starke Szene? Merk sie dir":
        "멋진 장면인가요? 표시해 두세요",
    "Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}":
        "키 하나로 녹화에서 그 위치를 표시하고, 원하면 마지막 몇 초를 바로 클립으로 저장합니다. 아직 고른 키가 없으며 설정 → 단축키에서 고를 수 있습니다. {recording}",
    "Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.":
        "녹화는 아직 꺼져 있으며 설정 → 녹화에서 켤 수 있습니다.",
    "Fog Scout nimmt deine Runden selbst auf.":
        "라운드는 Fog Scout가 직접 녹화합니다.",
    "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.":
        "라운드는 OBS가 녹화하고, Fog Scout가 그 시점을 알려 줍니다.",
    "Clips schnell teilen":
        "클립을 빠르게 공유",
    "Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du dafür nicht.":
        "‘빠른 공유’로 클립을 자르고, 이름을 가리고, 저장합니다. 큰 편집기는 필요 없습니다.",
    "Sieh, wie es läuft":
        "성적을 확인하세요",
    "Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein.":
        "라운드, 맵, 대기 시간, 연속 기록은 Fog Scout가 직접 셉니다. 정확한 킬과 탈출은 매치 데이터를 추가하면 됩니다. 나중에 ‘도움말’에서 설정하세요.",
    "Nicht gefunden? Such danach":
        "못 찾겠나요? 검색하세요",
    "Strg+F findet jede Einstellung, jede Seite und jede Map.":
        "Ctrl+F로 모든 설정, 페이지, 맵을 찾을 수 있습니다.",
    "Das war’s schon":
        "이게 전부입니다",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die Match-Daten und das Handbuch. {pages}":
        "왼쪽 아래 ‘도움말’에서 이 소개를 언제든 다시 시작할 수 있습니다. 매치 데이터 안내와 설명서도 그곳에 있습니다. {pages}",
    "Kurze Einführung":
        "짧은 소개",
    "Hilfe":
        "도움말",
    "Einführung, Handbuch, Einrichtung und Kontakt.":
        "소개, 설명서, 설정 도우미, 연락처.",
    "Einführung starten":
        "소개 시작",
    "In rund zwei Minuten durch das Wichtigste.":
        "약 2분 만에 가장 중요한 것만.",
    "Für genaue Kills, Escapes und Bloodpoints.":
        "정확한 킬, 탈출, 블러드포인트를 위해.",
    "Einrichtung nochmals starten":
        "설정 다시 시작",
    "Sprache, Overlay, Hotkeys und mehr.":
        "언어, 오버레이, 단축키 등.",
    "Handbuch":
        "설명서",
    "Alles im Einzelnen, auf GitHub im Browser.":
        "모든 내용을 자세히, 브라우저에서 GitHub로 (영어).",
    "Fragen, Fehler und Ideen.":
        "질문, 오류, 아이디어.",
    "Die Seite liess sich nicht öffnen. Hier findest du sie: {url}":
        "페이지를 열 수 없습니다. 주소: {url}",
    "Bewegung im Fenster":
        "창 안의 움직임",
    "Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still.":
        "소개의 작은 그림과 검색이 서서히 나타나는 효과에 적용됩니다. ‘끄기’를 고르면 모두 움직이지 않습니다.",
    "Wie Windows":
        "Windows와 같게",
    "An":
        "켜기",
    # FSC-0094: the last page of the setup and the overview's one card
    "Weiteres einrichten":
        "더 설정하기",
    "Alles hier ist freiwillig und geht auch später.":
        "여기는 모두 선택 사항이며 나중에 해도 됩니다.",
    "Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin.":
        "정확한 킬, 탈출, 블러드포인트를 위해. 안내가 차례로 도와줍니다.",
    "Anleitung öffnen …":
        "안내 열기 …",
    "Öffnet die Anleitung für die Match-Daten.":
        "매치 데이터 안내를 엽니다.",
    "Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein.":
        "모든 라운드를 자동으로 녹화합니다. OBS로도, Fog Scout만으로도 됩니다.",
    "Auswählen …":
        "선택 …",
    "Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.":
        "녹화 설정으로: 무엇으로, 어디에, 얼마나.",
    "Mit OBS verbinden …":
        "OBS와 연결 …",
    "Spotify, YouTube und ein KI-Dienst.":
        "Spotify, YouTube, AI 서비스.",
    "Ansehen …":
        "보기 …",
    "Zu den Diensten in den Einstellungen.":
        "설정의 서비스로 갑니다.",
    "In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach Administratorrechten.":
        "DBD가 어느 지역에서 매치를 찾을지 정합니다. 이때만 Windows가 관리자 권한을 요청합니다.",
    "Regionen wählen …":
        "지역 선택 …",
    "Öffnet die Seite Server.":
        "‘서버’ 페이지를 엽니다.",
    "Genaue Kills und Escapes":
        "정확한 킬과 탈출",
    "Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein paar Minuten.":
        "수치는 통계 페이지에서 옵니다. 안내가 한 단계씩 도와주며 몇 분이면 됩니다.",
    "Jetzt einrichten":
        "지금 설정",
    "Nicht mehr zeigen":
        "다시 표시하지 않음",
    "Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“.":
        "이 알림은 다시 나오지 않습니다. 안내는 ‘도움말’에 있습니다.",
    "Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.":
        "이 알림은 다시 나오지 않습니다. 소개는 ‘도움말’에 있습니다.",
    "Einführung fortsetzen?":
        "소개를 계속할까요?",
    "Es geht dort weiter, wo du aufgehört hast.":
        "멈췄던 곳에서 이어집니다.",
    "Weitermachen":
        "이어서 하기",
    "Zeigt die nächste Station der Einführung.":
        "소개의 다음 단계를 보여 줍니다.",
    "Neu: kurze Einführung":
        "새 기능: 짧은 소개",
    "In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts.":
        "약 2분 만에 가장 중요한 것만. 설정은 바뀌지 않습니다.",
    "Zeigen":
        "보기",
    "Startet die Einführung.":
        "소개를 시작합니다.",
    "Zieh es, wohin du willst":
        "원하는 곳으로 끌어다 놓기",
    "Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten rücken das gewählte Element genau zurecht.":
        "‘배치’를 누르면 여기 미리보기나 게임 안에서 요소를 끌 수 있습니다. 화살표 키로 선택한 요소를 세밀하게 옮깁니다.",
    "Schneller Platz, passende Grösse":
        "빠른 위치, 알맞은 크기",
    "Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du gleich dort ein.":
        "‘빠른 위치’에서 한 번 클릭하면 선택한 요소가 자리를 잡습니다. 크기와 불투명도도 바로 그곳에서 정합니다.",
    "Jedes Element, wie du es magst":
        "모든 요소를 취향대로",
    "Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, welche Zeilen du siehst.":
        "위에서 요소를 고르면 그 요소의 설정이 여기에 나타납니다. 예를 들어 시스템 값에서는 어떤 줄을 볼지 정합니다.",
    "Alles auf einmal, ohne Risiko":
        "한 번에 모두, 걱정 없이",
    "Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück.":
        "프리셋은 모든 요소를 새로 배치합니다. 마음에 들지 않으면 ‘실행 취소’로 이전 상태로 돌아갑니다.",
    "Schnell zur richtigen Karte":
        "맞는 맵을 빠르게",
    "Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die zuletzt gespielten Maps oder einen Realm.":
        "몇 글자면 충분하고, Enter를 누르면 첫 결과가 게임에 표시됩니다. 옆에서는 즐겨찾기, 최근 플레이한 맵 또는 한 렐름만 볼 수 있습니다.",
    "Deine Notiz spielt mit":
        "메모도 함께 플레이",
    "Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der Karte.":
        "맵을 열고 기억하고 싶은 것을 적어 두세요. 다음에 그곳에서 플레이하면 게임 안 맵 아래에 표시됩니다.",
    "Karten nach deinem Geschmack":
        "취향에 맞는 맵",
    "Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes Bild.":
        "여기서 모든 맵의 스타일을 고릅니다. 페이지 아래의 ‘맵 이미지 추가 …’로 내 이미지를 쓸 수 있습니다.",
    "Nach der ersten Runde geht es los":
        "첫 라운드가 끝나면 시작됩니다",
    "Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu.":
        "그러면 여기서 어떻게 되고 있는지 한눈에 볼 수 있습니다. ‘자세히’를 누르면 항목별로 더 볼 수 있습니다.",
    "Vom Überblick ins Detail":
        "개요에서 자세히",
    "„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder einen Killer zeigt nur diese Runden.":
        "‘자세히’는 차트를 더 자세히 열고 ‘개요’는 되돌아갑니다. 맵이나 살인마를 클릭하면 그 라운드만 표시됩니다.",
    "Nur die Runden, die du meinst":
        "원하는 라운드만",
    "Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region.":
        "기간과 역할은 바로 고릅니다. ‘필터’에는 살인마, 맵, 지역 등 더 많은 항목이 있습니다.",
    "Deine Rekorde":
        "나의 기록",
    "Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde.":
        "‘기록’에는 가장 긴 연속 기록, 최고의 한 주, 가장 긴 라운드가 있습니다.",
    "Noch mehr mit Match-Daten":
        "매치 데이터로 더 많이",
    "Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt durch.":
        "퍽과 블러드포인트도 볼 수 있습니다. ‘도움말’ → ‘매치 데이터 설정’이 단계별로 안내합니다.",
    "„{page}“ kurz vorstellen?":
        "‘{page}’을(를) 짧게 소개할까요?",
    "Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.":
        "이 페이지의 핵심을 1분 만에 보여 줍니다. 나중에 ‘도움말’에서도 볼 수 있습니다.",
    "Nicht jetzt":
        "나중에",
    "Nie mehr fragen":
        "다시 묻지 않기",
    "Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.":
        "이 페이지에서는 다시 묻지 않습니다. 소개는 ‘도움말’에 있습니다.",
    "Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.":
        "어느 페이지에서도 다시 묻지 않습니다. 모든 소개는 ‘도움말’에 있습니다.",
    "Einführung: {page}":
        "소개: {page}",
    "Stellt die Seite „{page}“ kurz vor.":
        "‘{page}’ 페이지를 짧게 소개합니다.",
    "Schneiden auf der Zeitleiste":
        "타임라인에서 자르기",
    "Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den markierten Clip.":
        "클립의 시작이나 끝을 끌면 짧아집니다. ‘분할’은 재생 헤드에서 클립을 나누고, ‘삭제’는 선택한 클립을 제거합니다.",
    "Klick ins Bild":
        "화면을 클릭하세요",
    "Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort.":
        "빈 곳을 클릭하면 메뉴가 열립니다. 가리기 상자, 텍스트, 화살표, 상자가 바로 그 자리에 들어갑니다.",
    "Abspielen, Anfang und Ende":
        "재생, 시작과 끝",
    "Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir den ganzen Schnitt an.":
        "스페이스 바로 재생하고 멈춥니다. 그 옆에서 클립의 시작과 끝을 정하고 편집 전체를 볼 수 있습니다.",
    "Alles Weitere unter „Mehr“":
        "나머지는 모두 ‘더보기’에",
    "In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am schnellsten mit der Suche (Strg+F).":
        "오른쪽 열에는 ‘가리기’, ‘텍스트·확대’, ‘소리’가 있습니다. 나머지는 모두 ‘더보기’에 있으며, 검색(Ctrl+F)이 가장 빠릅니다.",
    "Fertig? Dann exportieren":
        "다 됐나요? 내보내세요",
    "Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ sichert nur das Projekt zum Weiterarbeiten.":
        "Discord나 YouTube처럼 클립의 용도를 고르면 Fog Scout가 알맞은 동영상을 만듭니다. ‘저장’은 나중에 이어서 할 수 있게 프로젝트만 저장합니다.",
    "Stellt den Editor in einer Minute vor.":
        "편집기를 1분 만에 소개합니다.",
    "Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).":
        "핵심을 1분 만에 보여 줍니다. 나중에 ‘단축키’(? 키)에서도 볼 수 있습니다.",
    "Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.":
        "편집기에서는 다시 묻지 않습니다. 소개는 ‘단축키’(? 키)에 있습니다.",
    "Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter „Hilfe“.":
        "이제 어디에서도 묻지 않습니다. 이 소개는 ‘단축키’(? 키)에, 나머지는 기본 창의 ‘도움말’에 있습니다.",
    # FSC-0100: Fog Scout's own profile and scene collection in OBS
    "Einrichtung in OBS":
        "OBS 구성",
    "Einrichtung in OBS:":
        "OBS 구성:",
    "Meine Einrichtung behalten":
        "내 구성 유지",
    "Eigenes Profil anlegen":
        "별도 프로필 만들기",
    "Meine behalten":
        "내 것 유지",
    "Eigenes Profil":
        "별도 프로필",
    "Zurück zu meiner OBS-Einrichtung":
        "내 OBS 구성으로 돌아가기",
    "Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht.":
        "별도 프로필을 쓰면 내 장면과 설정은 그대로 유지됩니다. DBD 창을 녹화하므로 DBD를 ‘창 모드 전체 화면’으로 설정하세요. 독점 전체 화면에서는 녹화할 수 없습니다.",
    "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.":
        "다음에 ‘OBS 설정’을 누르면 적용됩니다. 별도 프로필 ‘Fog Scout’에는 전용 장면 모음이 있습니다. OBS는 DBD가 시작되면 전환하고 이후 되돌아가며, 녹화나 방송 중에는 전환하지 않습니다.",
    "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ bleibt in OBS liegen, löschen kannst du es dort.":
        "OBS가 이전 프로필과 장면 모음을 다시 사용합니다. 프로필 ‘Fog Scout’는 OBS에 남으며 OBS에서 삭제할 수 있습니다.",
    "Richte das eigene Profil in OBS ein …":
        "OBS에 별도 프로필을 설정하는 중…",
    "Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück.":
        "프로필 ‘Fog Scout’가 설정되었습니다. DBD가 시작되면 OBS가 전환하고 이후 되돌아갑니다.",
    "OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück.":
        "OBS가 프로필 ‘Fog Scout’를 사용 중이며 DBD가 끝나면 되돌아갑니다.",
    "Fog Scout hat OBS geöffnet": "Fog Scout가 OBS를 열었습니다",
    "Deine Runden werden aufgenommen.": "라운드가 녹화됩니다.",
    "OBS nutzt das Profil „Fog Scout“.":
        "OBS가 프로필 ‘Fog Scout’를 사용합니다.",
    "OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. Klicke danach noch einmal auf „OBS einrichten“.":
        "OBS가 녹화 중이거나 방송 중이거나 마지막 몇 초를 보관 중입니다. 이때 Fog Scout는 프로필을 전환하지 않습니다. 그 후 ‘OBS 설정’을 다시 클릭하세요.",
    "Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein.":
        "OBS에서 직접 전환했으므로 그대로 둡니다. ‘OBS 설정’을 누르면 별도 프로필이 다시 켜집니다.",
    "Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst.":
        "이전 프로필이나 장면 모음이 OBS에 더 이상 없습니다. OBS에서 직접 선택하세요.",
    "Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an.":
        "프로필 ‘Fog Scout’가 OBS에 더 이상 없습니다. ‘OBS 설정’을 누르면 새로 만듭니다.",
    "Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert.":
        "별도 프로필을 설정할 수 없었습니다. OBS의 내 구성은 변경되지 않았습니다.",
    "Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist.":
        "Fog Scout가 내 구성을 기억할 수 없어 OBS를 그대로 둡니다.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“.":
        "OBS에 연결할 수 없습니다. OBS를 열고 ‘OBS 설정’을 다시 클릭하세요.",
    "OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen.":
        "OBS가 다시 내 구성을 사용합니다. 프로필 ‘Fog Scout’는 OBS에 남습니다.",
    "In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung.":
        "OBS에서 리플레이 버퍼가 아직 실행 중입니다. OBS에서 중지하면 OBS가 내 구성으로 되돌아갑니다.",
    "Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.":
        "소스 ‘{name}’은(는) 창 캡처가 아닙니다. OBS에서 이름을 바꾸면 Fog Scout가 새로 만듭니다.",
    "OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist.":
        "OBS가 녹화를 마치고 연결되면 바로 내 구성으로 되돌아갑니다.",
    "Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“.":
        "별도 프로필은 OBS로 녹화할 때만 쓸 수 있습니다. 먼저 ‘녹화 도구: OBS’를 선택하세요.",
    # FSC-0100: OBS is somewhere else while ours is chosen
    "OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein.":
        "OBS가 프로필 ‘Fog Scout’를 사용하고 있지 않습니다. ‘OBS 설정’을 누르면 다시 켜집니다.",
    "Aufgenommen wird, was du in OBS selbst eingerichtet hast.":
        "OBS에서 직접 설정한 내용이 녹화됩니다.",
    # FSC-0100: Fog Scout opens OBS itself
    "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.":
        "OBS 설정에서 한 가지만 바꿉니다. WebSocket 서버를 켭니다. 이를 위해 OBS를 한 번 닫아야 합니다. 그다음 Fog Scout가 OBS를 열고 연결합니다.",
    # FSC-0100: the guided set-up and its trial recording
    "Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein.":
        "이 포트에서 응답하는 것은 OBS가 아닙니다. ‘OBS 설정’을 클릭하거나 포트를 직접 입력하세요.",
    "Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter.":
        "테스트가 실제 녹화가 되어 계속 진행됩니다.",
    "Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt.":
        "OBS를 다른 용도로도 쓰나요? 별도 프로필을 쓰면 내 장면과 설정은 그대로 유지됩니다.",
    "Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner.":
        "녹화 드라이브가 거의 가득 찼습니다. 공간을 확보하거나 다른 폴더를 선택하세요.",
    "Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein.":
        "비밀번호가 OBS와 맞지 않습니다. ‘OBS 설정’을 클릭하거나 직접 입력하세요.",
    "Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner.":
        "녹화 폴더에 접근할 수 없습니다. 드라이브를 연결하거나 다른 폴더를 선택하세요.",
    "Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen.":
        "OBS에서 소리를 설정할 수 없었습니다. 그래서 Fog Scout는 아무것도 녹화하지 않았습니다.",
    "Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner nächsten Runde.":
        "OBS의 리플레이 버퍼가 실행 중이라 테스트가 방해될 수 있습니다. 대신 Fog Scout가 다음 라운드의 파일을 확인합니다.",
    "Die Einrichtung läuft noch. Klicke danach noch einmal.":
        "설정이 아직 진행 중입니다. 끝난 뒤 다시 클릭하세요.",
    "Die Probe ging nicht. Mehr dazu steht im Log.":
        "테스트에 실패했습니다. 자세한 내용은 로그에 있습니다.",
    "Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder.":
        "테스트 녹화가 비어 있거나 읽을 수 없습니다. OBS의 ‘설정 → 출력’에서 다른 인코더를 선택하세요.",
    "Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal.":
        "테스트 녹화가 검은색입니다. DBD를 ‘창 모드 전체 화면’으로 바꾸고 다시 클릭하세요.",
    "Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen.":
        "테스트는 이미 끝났고 OBS는 지금 다른 것을 녹화하고 있습니다. 테스트 파일은 그대로 남습니다.",
    "Die Probe wurde unterbrochen. Klicke noch einmal.":
        "테스트가 중단되었습니다. 다시 클릭하세요.",
    "Die Probeaufnahme läuft …":
        "테스트 녹화 중 …",
    "Die Probedatei bleibt liegen: {file}":
        "테스트 파일은 그대로 남습니다: {file}",
    "Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Discord와 마이크는 여기에서 켤 때만 녹음됩니다. 통화에 참여한 모든 사람이 녹화에 동의해야 합니다.",
    "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.":
        "창 하나로 모두 안내합니다: 폴더, 소리, 연결, 테스트 녹화.",
    "Es läuft gerade eine Aufnahme. Klicke danach noch einmal.":
        "지금 녹화 중입니다. 끝난 뒤 다시 클릭하세요.",
    "Fertig. OBS nimmt auf, Bild und Tonspuren sind da.":
        "완료. OBS가 녹화하며 화면과 오디오 트랙이 있습니다.",
    "Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft.":
        "완료. OBS가 녹화합니다. 화면과 게임 소리는 다음에 DBD가 시작될 때 확인합니다.",
    "Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Fog Scout가 지금은 OBS 없이 녹화합니다. 먼저 ‘녹화 방법: OBS’를 선택하세요.",
    "Fog Scout prüft die Probe …":
        "Fog Scout가 테스트를 확인하는 중 …",
    "In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner.":
        "녹화 폴더에 쓸 수 없습니다. 다른 폴더를 선택하세요.",
    "In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“.":
        "테스트에 소리가 빠졌습니다: 오디오 트랙 {want}개 중 {got}개가 있습니다. OBS의 ‘설정 → 출력’에서 오디오 트랙을 확인하세요.",
    "Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird.":
        "먼저 ‘OBS 설정’을 클릭해 별도 프로필을 만드세요.",
    "Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port und Passwort hier eintragen und testen.":
        "위 방법이 안 될 때만 직접: OBS의 ‘도구 → WebSocket 서버 설정’에서 서버를 켜고, 여기에 포트와 비밀번호를 입력해 테스트하세요.",
    "OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht. Läuft sie in OBS noch, kannst du sie auch dort stoppen.":
        "OBS가 더 이상 응답하지 않습니다. 다시 가능해지면 Fog Scout가 테스트를 중지합니다. OBS에서 아직 진행 중이면 그곳에서 직접 중지할 수도 있습니다.",
    "In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal.":
        "사용 중인 OBS에 내 목소리나 Discord를 녹음할 수 있는 직접 추가한 오디오 소스가 있습니다: {names}. Fog Scout는 이 소스를 음소거하지 않으며, 라운드 녹화에서도 마찬가지입니다. 괜찮으면 다시 클릭하세요.",
    "Mit eigenem Profil sind sie nie dabei.":
        "별도 프로필에서는 절대 포함되지 않습니다.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal.":
        "OBS에 연결할 수 없습니다. OBS를 열고 다시 클릭하세요.",
    "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\nUnter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\nEmpfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme.":
        "녹화는 OBS가 하고, Fog Scout가 라운드마다 시작하고 멈춥니다.\n‘연결 → OBS → 설정’에서 창이 모든 단계를 안내하고 마지막에 테스트 녹화를 합니다.\n권장: MKV 또는 하이브리드 MP4 형식, 게임 캡처 대신 창 캡처.",
    "OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt.":
        "OBS가 녹화합니다. ffmpeg가 없어 테스트를 확인할 수 없습니다.",
    "OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal.":
        "OBS가 지금 직접 녹화하고 있습니다. OBS에서 끝내고 다시 클릭하세요.",
    "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.":
        "OBS가 최대 5초 동안 녹화합니다. Fog Scout가 파일을 확인한 뒤 다시 삭제합니다.",
    "OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein.":
        "OBS가 다른 폴더에 녹화합니다. OBS의 ‘설정 → 출력’에서 녹화 폴더를 지정하세요.",
    "OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen.":
        "OBS가 녹화를 시작하지 않습니다. 대개 인코더 때문입니다. OBS의 ‘설정 → 출력’에서 다른 것을 선택하세요.",
    "OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal.":
        "OBS가 방송 중이거나 가상 카메라를 사용 중입니다. 끝난 뒤 다시 클릭하세요.",
    "Probe aufnehmen":
        "테스트 녹화",
    "Schalte die Aufnahme ein und wähle, wohin die Videos kommen.":
        "녹화를 켜고 영상을 저장할 위치를 선택하세요.",
    "Während einer Runde gibt es keine Probeaufnahme.":
        "라운드 중에는 테스트 녹화를 하지 않습니다.",
    "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.":
        "‘OBS의 소리 설정’이 꺼져 있습니다. 테스트는 OBS에서 직접 설정한 것을 녹음하며 마이크도 포함될 수 있습니다.",
    # FSC-0094: the chapter of the recordings
    "OBS oder Fog Scout nimmt auf":
        "OBS 또는 Fog Scout가 녹화합니다",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden sein.":
        "OBS는 선택이 더 많고, Fog Scout는 다른 프로그램이 필요 없습니다. 설정 → 녹화에서 고를 수 있습니다. Discord나 마이크 등으로 목소리를 녹음한다면 대화에 참여한 모두가 동의해야 합니다.",
    "Jede Runde zum Nachschauen":
        "모든 라운드를 다시 보기",
    "Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du wechselst zwischen Kacheln und Liste.":
        "라운드를 클릭하면 바로 여기 플레이어에서 열립니다. 필터와 정렬로 쉽게 찾고, 타일과 목록 보기를 바꿀 수 있습니다.",
    "Hier landen deine Clips":
        "클립은 여기에 모입니다",
    "Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden es sind, stellst du unter Einstellungen → Aufnahmen ein.":
        "{key} 키로 저장한 것은 편집기의 클립과 마찬가지로 ‘클립’ 탭에 들어갑니다. 몇 초를 저장할지는 설정 → 녹화에서 정합니다.",
    "Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten Sekunden speichert, wählst du unter Einstellungen → Hotkeys.":
        "편집기의 클립을 포함해 모든 클립은 ‘클립’ 탭에 들어갑니다. 마지막 몇 초를 바로 저장하는 키는 설정 → 단축키에서 고를 수 있습니다.",
    "Behalten, was dir wichtig ist":
        "소중한 라운드는 보관하기",
    "Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein.":
        "공간이 부족해지면 Fog Scout가 오래된 라운드를 삭제합니다. 플레이어의 별(‘보관’)을 켠 라운드는 그대로 남습니다. 얼마나 쓸지는 설정 → 녹화에서 정합니다.",
    # FSC-0135: an introduction for every page
    "Welche Map läuft gerade?":
        "지금 어떤 맵일까요?",
    "Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst du sie selbst.":
        "항상 맨 위에 나옵니다. 인식되지 않았다면 ‘스캔’이 도움이 됩니다. ‘맵 선택 …’으로 직접 고를 수도 있습니다.",
    "Ist alles bereit?":
        "모두 준비됐나요?",
    "Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst.":
        "인식, 녹화, PC, 서버가 여기 모여 있습니다. 문제가 있으면 여기서 가장 먼저 보입니다.",
    "Schnell ein und aus":
        "빠르게 켜고 끄기",
    "Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen.":
        "가장 중요한 기능은 설정에서 찾지 않고 여기서 바로 켜고 끕니다.",
    "Dein Tag auf einen Blick":
        "오늘을 한눈에",
    "Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs.":
        "Fog Scout가 오늘의 라운드를 여기서 셉니다. 아래에는 최근 라운드와 PC 수치가 있습니다.",
    "Wer hält länger durch?":
        "누가 더 오래 버틸까요?",
    "Erklärung":
        "설명",
    "Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du „Seite wechseln“. Die längere Chase bekommt den Punkt.":
        "먼저 맨 위의 ‘게임에서’를 켜세요. ‘추격 시작’으로 시계가 시작되고, 쓰러지면 ‘쪽 바꾸기’를 누릅니다. 더 긴 추격이 점수를 얻습니다.",
    "Im Spiel mit Tasten":
        "게임에서는 키로",
    "Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen.":
        "버튼 안의 작은 칸을 클릭하고 원하는 키를 누르세요. DBD를 벗어나지 않고 시계를 다룰 수 있습니다.",
    "Die Tafel im Spiel":
        "게임 속 점수판",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier.":
        "맨 위의 ‘게임에서’ 스위치로 켭니다. 위치, 크기, 불투명도는 여기서 고릅니다.",
    "Vier Timer, deine Wahl":
        "네 개의 타이머, 원하는 대로",
    "Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit.":
        "이름을 클릭하고 무엇을 잴지 고르세요. 언훅 보호, 퍽 또는 직접 정한 시간입니다.",
    "Ein Tastendruck genügt":
        "키 한 번이면 충분",
    "Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer.":
        "오른쪽의 작은 칸을 클릭하고 원하는 키를 누르세요. 맨 위의 ‘게임에서’가 켜져 있으면 그 키로 타이머가 시작됩니다.",
    "Manches geht von selbst":
        "저절로 되는 것도 있습니다",
    "Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die Hook-Stufen zeigen lassen.":
        "원하면 누군가 갈고리에서 구출될 때 타이머가 저절로 시작됩니다. 살인마일 때는 갈고리 단계도 표시할 수 있습니다.",
    "Die Timer im Spiel":
        "게임 속 타이머",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier.":
        "맨 위의 ‘게임에서’ 스위치로 켭니다. 위치, 모양, 크기는 여기서 고릅니다.",
    "Stell ein Team zusammen":
        "팀을 꾸려 보세요",
    "Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst du ihn oder nimmst ihn heraus.":
        "칸을 클릭하고 아래에서 퍽을 고르세요. 더블 클릭하면 들어갑니다. 오른쪽 클릭으로 복사하거나 뺄 수 있습니다.",
    "Wer repariert mit wem?":
        "누가 누구와 수리할까요?",
    "Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator.":
        "‘생존자’ 옆의 글자를 클릭하면 팀을 나눌 수 있습니다. 같은 글자는 같은 발전기라는 뜻입니다.",
    "Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum Beispiel Heilen.":
        "퍽은 결과를 얼마나 바꾸는지에 따라 정렬됩니다. 그 위에서 치료처럼 무엇을 계산할지 고릅니다.",
    "Das Ergebnis":
        "계산 결과",
    "Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den Unterschied.":
        "큰 숫자는 바꿀 때마다 다시 계산됩니다. ‘비교용으로 기억’으로 지금 상태를 남기면 차이를 볼 수 있습니다.",
    "Gute Builds behalten":
        "좋은 빌드 간직하기",
    "„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück.":
        "‘빌드 저장’으로 전부 보관하고, ‘내 빌드’로 다시 불러옵니다.",
    "Wo soll DBD suchen?":
        "DBD가 어디서 찾게 할까요?",
    "Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto länger kann die Suche dauern.":
        "타일마다 내 핑이 나옵니다. 플레이하고 싶은 지역을 클릭하세요. 적을수록 검색이 오래 걸릴 수 있습니다.",
    "Erst anwenden, dann gilt es":
        "적용해야 효력이 생깁니다",
    "Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt.":
        "이때 Windows가 동의를 묻습니다. 그다음 DBD를 다시 시작하면 선택이 반영됩니다.",
    "Alles wieder wie vorher":
        "모두 원래대로",
    "„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen.":
        "‘모두 허용’은 선택을 되돌립니다. 그러면 DBD가 다시 모든 지역에서 찾습니다.",
    "Nach Themen geordnet":
        "주제별로 정리",
    "Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist.":
        "여기서 영역을 고르세요. 공간이 충분하면 바로 옆에 현재 설정이 보입니다.",
    "Ein Wort genügt":
        "한 단어면 충분",
    "Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert hast.":
        "찾는 것을 입력하면 맞는 줄만 남습니다. 옆의 버튼은 무엇을 바꿨는지 보여 줍니다.",
    "Was hast du geändert?":
        "무엇을 바꿨나요?",
    "Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start.":
        "이 버튼은 처음 시작할 때와 다르게 설정한 줄만 보여 줍니다.",
    "Damit nichts verloren geht":
        "아무것도 잃지 않도록",
    "„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen neuen PC. Aufnahmen und Clips sind nicht dabei.":
        "‘백업 …’은 라운드, 매치 데이터, 설정, 직접 추가한 맵을 파일 하나에 담습니다. 새 PC로 옮길 때 쓸 수 있습니다. 녹화와 클립은 들어 있지 않습니다.",
    "Was Fog Scout gemacht hat":
        "Fog Scout가 한 일",
    "Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten.":
        "모든 인식과 메시지가 시각과 함께 여기 있습니다. 가장 새로운 것이 아래입니다.",
    "Nur das, was du suchst":
        "찾는 것만 보기",
    "Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen.":
        "버튼은 오류처럼 한 종류의 줄만 보여 줍니다. 옆에서 단어로 검색할 수도 있습니다.",
    "Etwas klappt nicht?":
        "무언가 안 되나요?",
    "„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest du unter „Hilfe“ → „Kontakt“.":
        "‘진단 정보 복사’는 문제를 찾는 데 도움이 되는 내용을 모읍니다. 메시지에 붙여 넣으세요. 연락 방법은 ‘도움말’ → ‘연락처’에 있습니다.",
    "Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.":
        "다른 페이지는 처음 열 때 짧게 소개됩니다. 한 번 시작할 때마다 하나씩입니다.",
    "Jede Seite hat dort auch eine eigene kurze Einführung.":
        "모든 페이지에는 그곳에 각각 짧은 소개도 있습니다.",
    "Verbinden": "연결",
    "Was ist neu": "새로운 기능",
    "Die Neuerungen dieser Version und der früheren.": "이 버전과 이전 버전의 새로운 내용입니다.",
    "Ausserdem": "그 밖에",
    "Frühere Versionen": "이전 버전",
    "Fog Scout {version} ist installiert": "Fog Scout {version} 설치 완료",
    "Später findest du das unter „Hilfe“.": "나중에 ‘도움말’에서 다시 볼 수 있습니다.",
    # FSC-0127: the sound of our own profile in OBS
    "In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter „Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus.":
        "OBS에 마이크가 설정되어 있지 않아 녹화에 내 목소리가 없습니다. OBS의 ‘설정 → 오디오 → 마이크/Aux 오디오’에서 선택하세요.",
    "„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.":
        "‘Discord’가 꺼져 있어도 ‘기타 데스크톱 소리’에는 Discord 소리도 녹음됩니다.",
    # FSC-0125
    "nur mit weiteren Survivorn am selben Generator": "같은 발전기에 다른 생존자가 있을 때만",
    "nach der Performance, solange sie wirkt": "연주 후, 효과가 이어지는 동안",
    "nach einem Kick": "걷어차기 후",
    "an den drei Generatoren, die am nächsten beieinander stehen": "서로 가장 가까운 발전기 세 대에서",
    "nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung": "토템을 정화하거나 축복한 후, 다음 부상 전까지",
    "nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung": "Hex 토템을 정화하거나 축복한 후, 다음 부상 전까지",
    "{s} s lang nach einem gemeinsam fertigen Generator": "함께 발전기를 완료한 후 {s}초 동안",
    "nur mit Great Skill Checks in Folge": "대성공 스킬 체크가 이어질 때만",
    "nach der Invocation im Keller": "지하실에서 소환 의식 후",
    "mit allen Tokens aus Truhen": "상자에서 토큰을 모두 얻었을 때",
    "mit allen Tokens aus Befreiungen": "갈고리 구출로 토큰을 모두 얻었을 때",
    "nur bei verfehlten Skill Checks": "스킬 체크에 실패했을 때만",
    "nach der Performance, nur bei den anderen": "연주 후, 다른 생존자에게만",
    "Bedingung: {what}": "조건: {what}",
    "Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken.":
        "무엇에 도움이 될지 고르세요. 숫자는 선택한 퍽 중 몇 개가 그곳에서 작동하는지를 나타냅니다.",
    "Gilt immer.": "항상 적용됩니다.",
    "Was die Perks tun": "퍽의 효과",
    "Quellen und Regeln": "출처와 규칙",
    "Füllen": "채우기",
    "Tauschen": "교체",
    "Eingesetzt ({n})": "넣음 ({n})",
    "Getauscht": "교체됨",
    "{new} statt {old}": "{old} 대신 {new}",
    "Alle Annahmen": "모든 가정",
    "{name} spart am meisten: {t}.": "가장 많이 줄여 주는 것은 {name}: {t}.",
    "{name} hilft am meisten: {t}.": "가장 도움이 되는 것은 {name}: {t}.",
    "Keiner der gewählten Perks hilft hier.": "선택한 퍽 중 여기서 도움이 되는 것이 없습니다.",
    "Der Killer kostet {t}, das meiste durch {what}.": "살인마로 인한 손실은 {t}, 가장 큰 원인은 {what}입니다.",
    "Der Killer kostet {t}.": "살인마로 인한 손실은 {t}입니다.",
    "{name} bremst am meisten: {t}.": "가장 방해가 되는 것은 {name}: {t}.",
    "Freie Perk-Plätze beim Killer: {n}.": "살인마의 빈 퍽 칸: {n}개.",
    "Freie Perk-Plätze bei den Survivorn: {n}.": "생존자의 빈 퍽 칸: {n}개.",
    "Annahmen, die dieses Ergebnis am meisten ändern": "이 결과를 가장 많이 바꾸는 가정",
    "So viele Builds zählen mit.": "이만큼의 빌드를 계산에 넣습니다.",
    "Setzt die Builds zurück auf den Stand davor.": "빌드를 이전 상태로 되돌립니다.",
    "Freie Plätze des Killers füllen ({n})": "살인마의 빈 칸 채우기 ({n})",
    "{name} bringt hier wenig": "{name}: 여기서는 효과가 작음",
    "gerechnet mit {n} ({what})": "{n}(으)로 계산 ({what})",
    "den Kick an jedem Generator": "발전기마다 한 번의 걷어차기",
    "die {n} Kicks an jedem Generator": "발전기마다 {n}번의 걷어차기",
    "Ohne Wirkung auf „{area}“": "“{area}”에 효과 없음",
    "Sie wirken anderswo.": "다른 곳에서 작동합니다.",
    "Nicht berechnet": "계산 안 함",
    "Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl.": "속도나 시간에 영향이 없거나 확인된 수치가 없습니다.",
    "ändert hier nichts": "여기서는 변화 없음",
    "Freie Survivor-Plätze füllen ({n})": "생존자의 빈 칸 채우기 ({n})",
    "Freie Plätze von Survivor {i} füllen ({n})": "생존자 {i}의 빈 칸 채우기 ({n})",
    "{name} zählt nur halb": "{name}: 절반만 적용",
    "{name} zählt nur zu {p} %": "{name}: {p} %만 적용",
    "{name} ist der grössere Bonus.": "{name} 쪽이 더 큰 보너스입니다.",
    "Setzt {new} an die Stelle von {old} bei {who}.": "{who}의 {old} 자리에 {new}을(를) 넣습니다.",
    "{name} wirkt hier nicht": "{name}: 여기서는 효과 없음",
    "Öffnet den Bereich „{area}“.": "“{area}” 영역을 엽니다.",
    "zählt hier nur zu {p} %": "여기서는 {p} %만 적용",
    "So viele der gewählten Perks wirken hier: {n}": "여기서 작동하는 선택한 퍽: {n}개",
    "Mit {v}: {t} schneller": "{v}일 때: {t} 빠름",
    "Mit {v}: {t} langsamer": "{v}일 때: {t} 느림",
    "Gute Perks für „{area}“: {a} wird {b}.": "“{area}”에 좋은 퍽: {a} → {b}.",
    "Es wirkt bei „{area}“: {row} {b} statt {a}.": "“{area}”에서 작동: {row} {b} (없으면 {a}).",
    "Rechnet …": "계산 중…",
    "Für diese Builds gibt es hier nichts vorzuschlagen.": "이 빌드에는 여기서 제안할 것이 없습니다.",
    "Für die freien Plätze gibt es hier keinen Perk, der hilft.": "여기서는 빈 칸에 넣어 도움이 되는 퍽이 없습니다.",
    "{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.":
        "{who}에게 남은 빈 칸이 없습니다. 다른 생존자의 빈 칸을 고르세요.",
    "{name} stattdessen: {a} wird {b}.": "대신 {name}: {a} → {b}.",
    "Setzt diese Perks ein:": "다음 퍽을 넣습니다:",
    "Nur was hier wirkt": "여기서 작동하는 것만",
    "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.":
        "아래에 모든 가정을 엽니다: 스킬 체크, 걷어차기, 이동, 효과 감쇠, 예시. 다시 클릭하면 닫힙니다.",
    "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.":
        "아래에 모든 결과 표를 엽니다. 기억해 둔 비교가 있으면 옆에 표시됩니다. 다시 클릭하면 닫힙니다.",
    "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.":
        "아래에 각 수치의 구성을 엽니다: 출처, 값, 비중, 조건. 다시 클릭하면 닫힙니다.",
    "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.":
        "아래에 선택한 퍽 중 발전기에 작동하는 것의 설명을 엽니다. 다시 클릭하면 닫힙니다.",
    "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.":
        "아래에 각 진영에 다음으로 가장 도움이 되는 퍽 하나를 보여 줍니다. 다시 클릭하면 닫힙니다.",
    "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.":
        "아래에 뽑기를 엽니다: 무작위 살인마 또는 무작위 퍽. 다시 클릭하면 닫힙니다.",
    "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.":
        "아래에 값의 출처와 계산 규칙을 엽니다. 다시 클릭하면 닫힙니다.",
    'ein gemerkter Kasten ist nicht lesbar':
        '기억된 상자 하나를 읽을 수 없습니다',
    'die Bildgrösse ist nicht bekannt':
        '화면 크기를 알 수 없습니다',
    'auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden':
        '화면에 보이는 내용이 너무 적어 게임 영역을 찾을 수 없습니다',
    'die Spielfläche liegt nicht in der Mitte des Bilds':
        '게임 영역이 화면 가운데에 있지 않습니다',
    'die Spielfläche ist sehr klein':
        '게임 영역이 매우 작습니다',
    'ffmpeg konnte das Bild nicht lesen':
        'ffmpeg가 화면을 읽지 못했습니다',
    'ffmpeg konnte das Bild nicht verdecken':
        'ffmpeg가 화면을 가리지 못했습니다',
    'die Festplatte ist voll':
        '디스크가 가득 찼습니다',
    'Namen liessen sich nicht verdecken: {why}':
        '이름을 가리지 못했습니다: {why}',
    'Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen':
        '이름을 가리지 못했습니다: {why}. 클립 편집기에서 직접 상자를 놓고 동영상을 내보내세요',
    'wartet, bis DBD geschlossen ist (Namen verdecken)':
        'DBD가 종료될 때까지 대기 (이름 가리기)',
    'zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen':
        '{drive}에 이름을 가린 사본을 만들 공간이 부족합니다',
    'YouTube: bereitet den Upload vor (Namen verdecken)':
        'YouTube: 업로드 준비 중 (이름 가리기)',
    'Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind.':
        'YouTube 업로드가 대기 중인 동안에는 ‘이름 가리기’와 기억된 상자도 지금 그대로 유지됩니다.',
    '{a} bis {b}':
        '{a}~{b}',
    'Verdeckt hochladen':
        '이름을 가리고 업로드',
    'Runde auf YouTube hochladen':
        '라운드를 YouTube에 업로드',
    'Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.':
        'YouTube 업로드에도 적용됩니다: 생존자 목록, 위쪽 가운데의 이름, 내 상자.',
    'Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.':
        '라운드는 이름을 가린 채 업로드됩니다. 결과 화면과 로비의 이름은 계속 읽을 수 있습니다.',
    '„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.':
        '‘이름 가리기’가 켜져 있습니다. 업로드 전에 Fog Scout는 생존자 목록, 위쪽 가운데의 이름, 내 상자를 가린 사본을 만듭니다.\n\n약 {minutes}분이 걸리며 DBD가 종료되어 있는 동안에만 진행됩니다. 사본은 약 {size} GB이며 업로드 후 삭제됩니다.\n\n결과 화면과 로비의 이름은 그대로 읽을 수 있습니다. 보이지 않게 하려면 먼저 그 부분을 잘라내세요.',
    # FSC-0130: a preview slower than real time
    "Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip und lade ihn selbst hoch.":
        "업로드하지 않음: {file}에서 이름이 보일 수 있습니다. 클립을 확인한 뒤 직접 업로드하세요.",
    "Die Survivor-Liste und der Name oben sind darin verdeckt.":
        "생존자 목록과 위쪽 이름이 가려져 있습니다.",
    "Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.":
        "실시간 재생을 따라가지 못합니다. 화면은 소리 없이 더 느리게 계속되며 내보내기에는 영향이 없습니다.",
    "Standard von Windows":
        "Windows 기본값",
    "{name} (nicht angeschlossen)":
        "{name}(연결 안 됨)",
    "Welches Mikrofon":
        "사용할 마이크",
    "Ein Wechsel gilt sofort, auch mitten in der Aufnahme.":
        "변경하면 녹화 중에도 바로 적용됩니다.",
    "{what} (nach dem Spiel)":
        "{what}(게임 종료 후)",
    "wartet auf YouTube":
        "YouTube 대기 중",
    "lädt hoch, {pct} %":
        "업로드 중, {pct}%",
    "{n} Videos warten":
        "동영상 {n}개 대기 중",
    "1 Video wartet":
        "동영상 1개 대기 중",
    "Nimmt das Video aus der Warteschlange. Die Datei bleibt.":
        "영상을 대기열에서 뺍니다. 파일은 그대로 남습니다.",
    "YouTube-Einstellungen":
        "YouTube 설정",
    "ist auf YouTube, die Playlist fehlt noch":
        "YouTube에 올라감, 재생목록 추가 대기 중",
    "wartet, bis sein Aufnahmeordner wieder gewählt ist":
        "해당 녹화 폴더가 다시 선택될 때까지 대기",
    "wartet":
        "대기 중",
    "Namen werden verdeckt":
        "이름이 가려집니다",
    "Export läuft weiter": "내보내기가 계속됩니다",
    "Der Clip wird auch ohne das Fenster fertig: {files}": "창을 닫아도 클립은 완성됩니다: {files}",
    "Hier stehen deine Clips und Runden, bis sie auf YouTube sind.": "클립과 라운드는 YouTube에 올라갈 때까지 여기에 표시됩니다.",
    "Kein Video wartet":
        "대기 중인 영상 없음",
    "Jetzt hochladen":
        "지금 업로드",
    "kommt gleich dran":
        "곧 시작",
    "Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann deinen Ping erhöhen und etwas Leistung kosten.":
        "이 영상만 바로 업로드합니다. 로비와 라운드 중에도 진행합니다. 핑이 올라가고 성능이 조금 떨어질 수 있습니다.",
    "Hält diesen Upload an, bis Lobby und Runde vorbei sind.":
        "로비와 라운드가 끝날 때까지 이 업로드를 멈춥니다.",
    "Während einer Runde lädt Fog Scout nur hoch, was du selbst startest.":
        "라운드 중에는 직접 시작한 것만 업로드합니다.",
    "Rechner zurückgesetzt":
        "계산기를 초기화했습니다",
    "Alle Builds sind leer, die Annahmen stehen auf den Startwerten.":
        "모든 빌드가 비워졌고 가정은 초기값으로 돌아갔습니다.",
    "{name} kopieren":
        "{name} 복사",
    "{name} einfügen":
        "{name} 붙여넣기",
    "{name} eingefügt.":
        "{name}: 붙여넣었습니다.",
    "Einfügen":
        "붙여넣기",
    "Ganzen Build kopieren":
        "빌드 전체 복사",
    "Build von Survivor {n}":
        "생존자 {n}의 빌드",
    "Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V.":
        "빌드 전체를 복사합니다. 퍽 하나는 우클릭 또는 Ctrl+C, 붙여넣기는 Ctrl+V.",
    "{name} kopiert.": "{name}: 복사했습니다.",
    "Fünf Generatoren, wie aufgeteilt": "발전기 5대, 나눈 대로",
    "fünf, wie aufgeteilt": "5대, 나눈 대로",
    "Ein Generator, allein": "발전기 1대, 혼자",
    "ein Generator, allein": "발전기 1대, 혼자",
    "ein Generator, zu {n}.": "발전기 1대, {n}명",
    "An getrennten Generatoren: {groups}.": "서로 다른 발전기: {groups}.",
    "Repariert mit {names}": "{names}와(과) 함께 수리",
    "Generator {letter}": "발전기 {letter}",
    "Klick: wer mit wem repariert.": "클릭: 누가 누구와 수리하는지.",
    "Team aufteilen: {how}": "팀 나누기: {how}",
    "Alle zusammen": "모두 함께",
    "Jeder allein": "각자 혼자",
    "Ohne {name} zählt {other} mehr: {a} % statt {b} %.": "{name}이(가) 없으면 {other}이(가) 더 많이 적용됩니다: {b} % → {a} %.",
    "Reihenfolge – das Stärkste zählt ganz:": "순서 – 가장 강한 것이 전부 적용됨:",
    "allein": "혼자",
    "Repariert allein": "혼자 수리",
    # FSC-0132: a folder of their own for farming rounds
    "Farming-Laufwerk nicht angeschlossen.":
        "파밍 녹화 드라이브가 연결되지 않았습니다.",
    "Farming: {size} frei":
        "파밍: {size} 남음",
    "Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "파밍 녹화 드라이브가 연결되지 않았습니다. 그동안 파밍 라운드는 일반 녹화 폴더에 남고 나중에 옮겨집니다.",
    "Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.":
        "파밍 녹화 드라이브에 공간이 없습니다. {file}은(는) 당분간 일반 녹화 폴더에 남습니다.",
    "Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.":
        "일반 녹화 폴더에 공간이 없습니다. {file}은(는) 당분간 파밍 폴더에 남습니다.",
    "{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.":
        "{file}은(는) 파밍 녹화 드라이브에 너무 큽니다(FAT32: 파일당 최대 4 GB). 원래 위치에 남습니다.",
    "{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.":
        "{file}을(를) 옮길 수 없어 원래 위치에 남습니다. Fog Scout를 다음에 시작한 뒤 다시 시도합니다.",
    "Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das Laufwerk, nicht der Buchstabe.":
        "파밍 라운드는 이 폴더에 저장되며 다른 드라이브도 됩니다. 라운드가 끝나면 Fog Scout가 그곳에 복사하고 사본을 확인한 뒤에야 원본을 삭제합니다. 이전 파밍 라운드는 그대로 남습니다. 드라이브 문자가 아니라 드라이브 자체를 기억합니다.",
    "Ordner für Farming-Runden wählen …":
        "파밍 라운드 폴더 선택 …",
    "Zurück zum Unterordner":
        "하위 폴더로 되돌리기",
    "Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden wieder in den Unterordner „Farming“.":
        "파밍 라운드용 폴더였습니다. 이제 모든 라운드가 여기에 저장되고, 파밍 라운드는 다시 하위 폴더 ‘Farming’에 들어갑니다.",
    "Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.":
        "녹화 폴더와 파밍 라운드 폴더는 서로의 안에 있을 수 없습니다. 다른 폴더를 선택하세요.",
    "Ordner für Farming-Runden":
        "파밍 라운드 폴더",
    "Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und bleiben im normalen Aufnahmeordner.":
        "이 드라이브는 FAT32로 포맷되어 있습니다. 4 GB 이상의 라운드는 저장할 수 없어 일반 녹화 폴더에 남습니다.",
    "Ordner für Farming-Runden gewählt.":
        "파밍 라운드 폴더를 선택했습니다.",
    "Farming-Runden kommen wieder in den Unterordner.":
        "파밍 라운드는 다시 하위 폴더에 들어갑니다.",
    "Nicht zwischen den normalen Runden.":
        "일반 라운드와 섞이지 않습니다.",
    "Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "파밍 라운드는 다시 녹화 폴더의 하위 폴더 ‘Farming’에 들어갑니다. 전용 폴더에 있는 것은 그대로 남고 목록에도 계속 보입니다.",
    # FSC-0133: a folder of their own for clips
    "Clip-Laufwerk nicht angeschlossen.":
        "클립 드라이브가 연결되지 않았습니다.",
    "Warte auf das Clip-Laufwerk …":
        "클립 드라이브를 기다리는 중 …",
    "Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.":
        "클립 드라이브가 연결되지 않았습니다. {file}은(는) 이제 일반 녹화 폴더의 ‘Clips’에 있습니다.",
    "Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.":
        "클립 드라이브가 연결되지 않았습니다. 이제 일반 녹화 폴더의 ‘Clips’에 있습니다.",
    "das Fenster wurde vorher geschlossen":
        "그 전에 창이 닫혔습니다",
    "Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "클립 드라이브가 연결되지 않았습니다. 그동안 즉석 클립은 일반 녹화 폴더에 남고 나중에 옮겨집니다.",
    "{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.":
        "{file}을(를) 클립 폴더로 옮길 수 없어 일반 녹화 폴더에 남습니다.",
    "Ordner für Clips":
        "클립 폴더",
    "Im Aufnahmeordner unter „Clips“.":
        "녹화 폴더의 ‘Clips’에 둡니다.",
    "Ordner für Clips wählen …":
        "클립 폴더 선택 …",
    "Zurück zum Aufnahmeordner":
        "녹화 폴더로 되돌리기",
    "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen neue Clips in den Aufnahmeordner.":
        "새 클립, 몽타주, 정지 이미지는 이 폴더의 하위 폴더 ‘Clips’에 저장되며 다른 드라이브도 됩니다. 즉석 클립(F8)은 라운드가 끝난 뒤 옮겨집니다. 이전 클립은 그대로 남고 목록에도 계속 보입니다. 드라이브가 없으면 새 클립은 녹화 폴더에 저장됩니다.",
    "Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "클립은 다시 녹화 폴더의 하위 폴더 ‘Clips’에 들어갑니다. 전용 폴더에 있는 것은 그대로 남고 목록에도 계속 보입니다.",
    "Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.":
        "클립 폴더와 겹칩니다. 그 안의 영상이 두 번 또는 잘못 표시될 수 있습니다. 다른 폴더를 선택하세요.",
    "Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. Wähle einen anderen Ordner.":
        "녹화 폴더 또는 파밍 라운드 폴더와 겹칩니다. 다른 폴더를 선택하세요.",
    "Ordner für Clips gewählt.":
        "클립 폴더를 선택했습니다.",
    "Clips kommen wieder in den Aufnahmeordner.":
        "클립은 다시 녹화 폴더에 저장됩니다.",
    # a video cut off on its way is named as what it is
    "das Video ist unvollständig, es endet früher, als die Datei angibt":
        "영상이 불완전합니다. 파일에 적힌 길이보다 일찍 끝납니다",
    # FSC-0100: a trial recording in which nothing of the game was heard
    "Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“.":
        "완료. OBS가 녹화하지만 테스트 녹화에서 게임 소리가 들리지 않습니다. DBD가 백그라운드에 있는 등 잠시 소리가 없었을 수 있습니다. 녹화에도 소리가 없으면 연결 → OBS에서 확인하세요.",
    'Aufnahmen löschen ({n})': '녹화 삭제({n})',
    'Clips löschen ({n})': '클립 삭제({n})',
    'Diese {n} Dateien von der Platte löschen?': '이 파일 {n}개를 드라이브에서 삭제할까요?',
    'Löscht alles Markierte von der Platte – nach Rückfrage.': '확인 후 선택한 파일을 모두 드라이브에서 삭제합니다.',
    # FSC-0081: "Minimal / Alles" in the window
    "Umfang":
        "기능 범위",
    "Minimal":
        "최소",
    "„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout dabei nicht aus dem Bild.":
        "‘최소’는 게임에서 맵, 맵 이름, 라운드 시간만 표시하며, 원하면 로드아웃도 표시합니다. 라운드는 계속 집계되고, 설정해 둔 매치 데이터도 계속 읽어옵니다. 점수와 결과는 화면에서 읽지 않습니다.",
    "die Datei ist noch in einem Programm geöffnet":
        "파일이 아직 프로그램에서 열려 있음",
    "verdeckt nichts":
        "아무것도 가리지 않음",
    "Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. Deine Daten bleiben.":
        "숨김: 통계, 녹화, 계산기, 1v1, 타이머, 오버레이의 나머지 부분. ‘서버’는 지역을 선택한 경우에만 남습니다. 데이터는 그대로 남습니다.",
    "Umstellen unter Einstellungen → Allgemein → Umfang.":
        "‘설정 → 일반 → 기능 범위’에서 바꿀 수 있습니다.",
    "Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.":
        "언제든지 바꿀 수 있습니다. ‘개요’ 페이지 위쪽이나 ‘설정 → 일반 → 기능 범위’에서 바꾸면 됩니다.",
    "„{page}“ gibt es nur bei „Alles“.":
        "‘{page}’은(는) ‘전체’에서만 사용할 수 있습니다.",
    "Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.":
        "라운드와 녹화가 끝나면 바뀝니다.",
    "Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.":
        "기능 범위를 바꾸지 못했습니다. 모든 것이 그대로 유지됩니다.",
    "Karte zeigen":
        "맵 표시",
    "Rundenzeit zeigen":
        "라운드 시간 표시",
    "Status und aktuelle Map auf einen Blick":
        "상태와 현재 맵을 한눈에",
    "{place}, Grösse {size} %, Deckkraft {opacity} %":
        "{place}, 크기 {size}%, 불투명도 {opacity}%",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.":
        "이 맵에 대한 메모입니다. 입력하는 동안 저장됩니다. 비워 두면 메모가 없습니다.",
    "Gilt für alle Maps.":
        "모든 맵에 적용됩니다.",
    "Nur bei „Alles“":
        "‘전체’에서만",
    "Wie viel soll Fog Scout zeigen?":
        "Fog Scout가 얼마나 보여 줄까요?",
    "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.":
        "맵, 맵 이름, 라운드 시간만. 로드아웃을 추가로 켤 수 있습니다.",
    "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.":
        "통계, 녹화, 계산기, 타이머, 1v1, 서버와 게임 내 더 많은 표시도 포함됩니다.",
    "Ohne Auswahl bleibt es bei „Alles“.":
        "선택하지 않으면 ‘전체’로 유지됩니다.",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.":
        "Fog Scout는 Windows와 함께 시작해 DBD가 실행될 때까지 알림 영역(시계 옆)에서 조용히 기다릴 수 있습니다.",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}":
        "왼쪽 아래 ‘도움말’에서 이 소개를 언제든 다시 시작할 수 있습니다. 설명서도 그곳에 있습니다. {pages}",
    "Namen verdecken":
        "이름 가리기",
    "Nur eine Tonspur nehmen":
        "오디오 트랙 하나만 사용",
    "In die Playlist":
        "재생목록에 추가",
    "ist auf YouTube":
        "YouTube에 올라감",
    "fertig":
        "완료",
    "Speicherorte":
        "저장 위치",
    "Jeder Ordner kann auf einer anderen Festplatte liegen.":
        "폴더마다 다른 드라이브를 쓸 수 있습니다.",
    "Im Unterordner „Farming“, wenn du sie unten getrennt ablegst.":
        "아래에서 따로 저장하도록 켜면 하위 폴더 ‘Farming’에 저장됩니다.",
    "Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.":
        "이미 기본 위치입니다: {path}\n\n다른 위치를 쓰려면 녹화 폴더 밖의 폴더를 선택하세요.",
    "Eigenes Dateifenster":
        "자체 파일 창",
    "Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht.":
        "저장하거나 선택할 때 Windows 창에 문제가 있을 때만 필요합니다.",
    "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner wählst. Mit Administratorrechten nimmt es immer das eigene.":
        "파일을 저장하거나 폴더를 선택할 때 Windows 창 대신 Fog Scout의 자체 창을 씁니다. 관리자 권한으로 실행 중이면 항상 자체 창을 씁니다.",
}
