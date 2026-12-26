# BatteryHub driver catalog

## airpods.cpp

### Apple proximity-pairing BLE advertisement (AirPods/Beats) (Apple, Beats) - ble_advert

Request: none (passive BLE advert listening)  
Reply: Apple manufacturer data (company 0x004C) walked as TLV (type,len); type 0x07 TLV required: n>=27, d[0]==07, d[1]==19, d[2]==01 (paired mode; 00=pairing), model=d[3]\|d[4]<<8 must have high byte 0x20. d[5] bit5 (0x20)=left bud broadcasting. cur=d[6]&0x0F, other=d[6]>>4 (nibble 0..10 => x10 %, >10 = unknown/-1). chg=d[7]>>4: bit0 broadcasting/single charging, bit1 other bud charging, bit2 case charg

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Apple, Beats | AirPods Max (Lightning) | 004C:200A | headset |
| Apple, Beats | AirPods Max (USB-C) | 004C:201F | headset |
| Apple, Beats | AirPods Max 2 | 004C:202D | headset |
| Apple, Beats | Powerbeats 3 | 004C:2003 | headset |
| Apple, Beats | BeatsX | 004C:2005 | headset |
| Apple, Beats | Beats Solo 3 | 004C:2006 | headset |
| Apple, Beats | Beats Studio 3 | 004C:2009 | headset |
| Apple, Beats | Beats Solo Pro | 004C:200C | headset |
| Apple, Beats | Powerbeats 4 | 004C:200D | headset |
| Apple, Beats | Beats Flex | 004C:2010 | headset |
| Apple, Beats | Beats Studio Pro | 004C:2017 | headset |
| Apple, Beats | Beats Solo 4 | 004C:2025 | headset |
| Apple, Beats | AirPods Pro 2 (dual-bud, any 0x20xx model id other than the single-battery list is decoded as dual-bud) | 004C:2014 | headset |
| Apple, Beats | AirPods Pro 3 (dual-bud) | 004C:2027 | headset |

## ajazz_ak992.cpp

### Evision/Telink report-04 battery query (cmd 1A), sequence-echo (AJAZZ) - hid_output+input

Request: Write (output report) 4 bytes zero-padded to report: 04 <lo> <hi> 1A, where lo/hi = little-endian low/high bytes of (USHORT)GetTickCount64() used as sequence. Flush input first. Write timeout 300 ms.  
Reply: Read input reports until match: count>=10, r[0]==04, r[1]==lo, r[2]==hi, r[3]==1A, r[5]==0, r[6]==0, r[8]<=100, r[9]<=2. percent=r[8]; charging=(r[9]!=0). (r[9]: 0 battery,1 charging,2 full per sibling drivers.)

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AJAZZ | AJAZZ AK992 (Telink 2.4 GHz receiver) | 320F:50C3 | keyboard |

## akg.cpp

### Airoha RACE battery query (id 0x0CD6) on AKG dongle (AKG, Harman) - hid_output+input (Write + GetInputReport polling)

Request: Write 62-byte output report (zero padded): 06 07 80 05 5A 03 00 D6 0C 00  (RACE cmd 05 5A, length 3, id 0x0CD6, agent 00). Sent once per poll.  
Reply: Poll GetInputReport(0x07) every 15 ms: [07][valid length N][80] then RACE frames. Scan b[3 .. min(size,3+b[1])) for 05 5D 05 00 D6 0C 00 at i..i+6; level=b[i+8] if <=100 (newest match wins). Stale frames beyond valid length are ignored (headset off => no reply frame). Example: 05 5D 05 00 D6 0C 00 00 32 = 50%. No charging flag.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AKG, Harman | AKG N9 Hybrid USB-C dongle | 0ECB:20D9 | headset |

## akko.cpp

### Evision FF1C:0092 report-4 status query with sum checksum (cmd 1A) (Akko) - hid_output+input

Request: Write 64 bytes: f[0]=04, f[3]=1A, f[4]=03, f[7]=55, rest 0; checksum sum=sum(f[3..63]) ; f[1]=sum&0xFF, f[2]=(sum>>8)&0xFF (LE16). Resulting frame: 04 <cs lo> <cs hi> 1A 03 00 00 55 00... Checksum = 0x1A+0x03+0x55 = 0x72 -> 04 72 00 1A 03 00 00 55. Write timeout 300 ms; Flush before.  
Reply: Accept report with size>=10, r[0]==04, r[3]==1A, r[8]<=100. percent=r[8]; charging=(r[9]!=0). Other reports skipped.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Akko | Akko V9 Dash Pro (Telink 2.4 GHz receiver, 'Akko 2.4G Wireless Mouse') | 38EE:000C | mouse |

## alienware.cpp

### Alienware AW920H FF13 report 06/07 battery query (XOR checked) (Alienware, Dell) - hid_output+input (SetOutputReport + GetInputReport / interrupt read)

Request: 62-byte report: 06 C0 0A 00... sent via SetOutputAndRead (HidD_SetOutputReport; arms a read, 20 ms) per attempt.  
Reply: Report 07 via GetInputReport(07) every 15 ms (or interrupt input). Layout: [07][C0][0A][09][00][linked][percent][charging][critical][..][..][critical pct][charge mode][checksum]. Valid when size>=14, r[0]==07, r[1]==C0, r[2]==0A, r[3]==09, XOR(r[3..12]) == r[13], r[6]!=0. pct = (r[8]==1)? r[11] : r[6]; reject >100. charging = r[7]==1 (r[12]: 0 normal,1/2 quick charge). 07 00 80 = no answer yet. Ex

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Alienware, Dell | Alienware AW920H Tri-Mode headset 2.4 GHz dongle | 413C:A515 | headset |

## arbiter.cpp

### DriverCore 0x83 feature-report battery status (Arbiter Akitsu) (Arbiter Studio) - hid_feature

Request: SetFeature 65 bytes: 00 00 00 02 02 00 83 00... (req[0]=report id 0, req[3]=02, req[4]=02, req[6]=83).  
Reply: After Sleep, GetFeature(0x00). Two layouts accepted: with leading report id: r.size()>=9, r[4]==02, r[6]==83 -> status=r[1], charging=r[7], level=r[8]; without: r.size()>=8, r[3]==02, r[5]==83 -> status=r[0], charging=r[6], level=r[7]. status A0=asleep; A1/A2=answered; other=none. level>100 rejected. charging = (chg==01). On a receiver, percent 0 => connected=false (mouse off/not linked); cable al

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Arbiter Studio | Arbiter Studio Akitsu (USB cable) | 373E:0009 | mouse |
| Arbiter Studio | Arbiter Studio Akitsu (8K receiver) | 373E:000A | mouse |
| Arbiter Studio | Arbiter Studio Akitsu 3950 (USB cable) | 373E:0038 | mouse |
| Arbiter Studio | Arbiter Studio Akitsu 3950 (8K receiver) | 373E:0039 | mouse |
| Arbiter Studio | Arbiter Studio Akitsu Medium (USB cable) | 373E:0066 | mouse |
| Arbiter Studio | Arbiter Studio Akitsu Medium (8K receiver) | 373E:0067 | mouse |

## ardor_fury_v2_protocol.h

### ARDOR GAMING Fury V2 passive 5-byte tier report (decoder only; header is used by misc_mice.cpp, not by an assigned .cpp) (ARDOR GAMING) - hid_input_passive

Request: none (passive; no HID commands are sent)  
Reply: ArdorFuryV2Percent(r,n): need n>=5, r[0]==03, r[1]==00, r[2]==40, (r[3]&0x0F)==03. tier=r[3]>>4: 1->25, 3->50, 7->75, F->100, else -1. Observed: 03 00 40 33 07 -> 50%; 03 00 40 73 08 -> 75%; 25%/100% inferred. Fifth byte varies and must not be used as signature. Caller needs 2 agreeing decoded tiers.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ARDOR GAMING | ARDOR GAMING Fury V2 receiver (shared with other Xenta devices) | 1D57:FA60 | mouse |

## areson.cpp

### Areson/CompX GetPower (cmd 04) 17-byte frames, checksum 0x55 (Redragon, Areson) - hid_feature (request) + hid_input (reply)

Request: SetFeature 17 bytes: 08 04 00x14 <cs>, cs = (BYTE)(0x55 - sum(bytes 0..15)) = 0x49 -> 08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49.  
Reply: Input report read (>=17 bytes): [09][04][00][..][..][..][level][charging][00...][checksum]. Valid if sum of all bytes & 0xFF == 0x55, r[0]==09, r[1]==04, r[2]==00, r[6]<=10. percent=Clamp100(r[6]*10); charging = r[7]!=0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Redragon, Areson | Areson 2.4G receiver: Redragon M913 Impact Elite / M915RGB-WL (name shown 'Redragon wireless mouse') | 25A7:FA07 | mouse |
| Redragon, Areson | Areson receiver variant (same family) | 25A7:FA08 | mouse |

## astro.cpp

### ASTRO A50 X / Gen 5 vendor protocol (FF32:0074, cmd 0C) (Logitech, ASTRO) - hid_output+input

Request: Write 64 bytes: 02 0C 03 00 06 0C 00... (request[0]=02,[1]=0C,[2]=3,[4]=06,[5]=0C). Flush first. No payload (battery only).  
Reply: Up to 8 reads: require n>=9, r[0]==02, r[1]==0C, r[2]>=6, r[2]+3<=size and <=n, r[3]==0, r[4]==06, r[5] in {00,0C}, r[6]<=100. percent=r[6]; charging=r[8]!=0. Unsolicited volume/mix events skipped. Reply layout: [02][0C][len][00][06][handle][percent][..][charging].

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Logitech, ASTRO | ASTRO A50 X base station | 046D:0B0B | headset |
| Logitech, ASTRO | ASTRO A50 Gen 5 | 046D:0B1C | headset |

### ASTRO A50 Gen 4 / Gen 3 / A20 legacy protocol (cmd 54 / 7C / 72) (ASTRO, Logitech) - hid_output+input

Request: Frame [02][cmd] (+ [len][payload] if payload non-empty), Write. Framing A: ReportId02 = 02 cmd ...; Framing B: NoReportId = 00 02 cmd ... (needed by some Gen 3 TXDP01 firmware); framing tried in order A,B (B first if cached for pid) and cached per pid after Ok/Error. Commands: 54 (status), 7C (batte  
Reply: Reply [02][status][len][payload...]; status 02=OK, 00=accepted, 01=error (read loop requires >=4 bytes, r[0]==02; 01 -> Error, 02 -> Ok). value=r[3]. cmd 54: bit0 (0x01) docked, bit1 (0x02) live 2.4 GHz link; connected = docked\|\|link else not connected (return). cmd 7C: bat&0x80 = charging, bat&0x7F = percent (<=100); charging also true if docked && pct<100; detail 'docked'. Gen 3 cmd 72: data=r

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASTRO, Logitech | ASTRO A50 Gen 4 (PlayStation/PC base) | 9886:002C | headset |
| ASTRO, Logitech | ASTRO A50 Gen 4 (Xbox/PC base) | 9886:002D | headset |
| ASTRO, Logitech | ASTRO A50 Gen 4 (Xbox/PC base) | 9886:002A | headset |
| ASTRO, Logitech | ASTRO A50 Gen 3 (TXDP01) | 9886:0015 | headset |
| ASTRO, Logitech | ASTRO A50 Gen 3 | 9886:0014 | headset |
| ASTRO, Logitech | ASTRO A50 Gen 3 | 9886:0018 | headset |
| ASTRO, Logitech | ASTRO A50 Gen 3 | 9886:001D | headset |
| ASTRO, Logitech | ASTRO A50 Gen 3 | 9886:0026 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0037 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0038 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0039 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0043 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0044 | headset |
| ASTRO, Logitech | ASTRO A20 Wireless | 9886:0045 | headset |

## atk_bitmouse.cpp

### ATK BITMOUSE (NK Nano dongle, FF05:0001) (ATK, VXE) - hid_output+input

Request: Write 64 bytes: 08 <cs> 72 02 00 01 <cmd> 01 00... ; cs = sum(bytes 2..63) & 0xFF = (0x76+cmd)&0xFF. cmd 07 (battery level) -> 08 7D 72 02 00 01 07 01; cmd 0F (charging flag) -> 08 85 72 02 00 01 0F 01. Flush before each.  
Reply: Read until r.size()>=8, r[0]==08, r[1]==72, r[5]==cmd; r[2]==FF = error (return -1); value=r[7]. Reply layout [08][72][status][seq][00][cmd][01][value]. level 1..100 required else skipped (asleep/off); charging = (Query(0x0F)==1).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ATK, VXE | ATK / VXE NK NANO dongle (VXE R1 NK and NearLink siblings; shown 'ATK / VXE NK mouse') | 373B:1216 | mouse |

### ATK 8K Nano dongle GetConfigData 0x82 (Holtek, FF10:0001) (ATK, VXE) - hid_feature (request) + hid_input (reply)

Request: SetFeature {00, 82} (report id 0, GetConfigData 0x82; 8-byte payload 82 00x7). Flush first.  
Reply: Input report whose r[0]==82 (others e.g. 0x12 DPI/rate notifications skipped; require read >=10 bytes): [82][rate][dpi stage][light mode][brightness][speed][color][reserved][battery][link]. link=r[9]; 0 => no mouse linked (dongle claimed, nothing reported). battery=r[8]: bit7 = charging, bits0..6 = percent; reject <1 or >100 (claimed, not reported). Key atknano8k:1178.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ATK, VXE | ATK 8K Nano dongle (shown 'ATK 8K Nano mouse'; shared by several ATK/VXE models) | 373B:1178 | mouse |

## atk_keyboard.cpp

### Evision keyboard report-04 query (ATK V75X / VGN / VXE, seq echo) (ATK, VGN, VXE, Feker) - hid_output+input

Request: Write 32 bytes: 04 <seq lo> <seq hi> 1A <b4> 00... ; b4 = 06 for VGN models, 00 otherwise; seq is a static counter seq = seq%0xFFFF+1 (1..65535). Flush first.  
Reply: Input report matching: n>=10, r[0]==04, r[1]==seq lo, r[2]==seq hi, r[3]==1A, r[5]==0, r[6]==0. Then r[8]>100 or r[9]>2 -> fail; percent=r[8]; charging = r[9]==1\|\|r[9]==2 (0 on battery, 1/2 charging). Non-matching reports skipped.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ATK, VGN, VXE, Feker | Evision 2.4G receiver: ATK V75X, VGN S99 / V98pro V2 / V98 PRO / N75 PRO / VXE75 V2 / VXE75, VXE V87 / V87 RGB, generic 'Wireless Gaming Keyboard' (Feker Alice80 etc.) | 320F:5088 | keyboard |
| ATK, VGN, VXE, Feker | same keyboards on USB cable | 320F:5055 | keyboard |

## atk_serial.cpp

### ATK N9 headset serial (virtual COM, 9600 8N1) 64-byte frames (ATK) - external_tool (USB CDC virtual COM port, not HID; Windows SetupAPI/CreateFile)

Request: Serial WriteFile of 64-byte frame {len=02, cmd, sub, 0...}. Status: 02 00 04 ...; battery: 02 00 03 ... Port config: 9600 baud, 8 data bits, no parity, 1 stop bit, binary, no CTS/DSR/XON flow, DTR and RTS enabled; PurgeComm RX/TX; timeouts ReadInterval 50, ReadTotalConstant 300, WriteTotalConstant 3  
Reply: Read until >=64 bytes buffered; frames not matching (buf[1]==cmd && buf[2]==sub) are discarded (headset pushes unsolicited frames); data = buf[3..63]. cmd00/sub04 status: data[1]==1 => connected to dongle. cmd00/sub03 battery: percent = Clamp100(data[1]&0x7F), charging = data[1]&0x80. N9 Ultra reports in 10% steps.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ATK | ATK N9 Pro (dongle) | 373B:11CB | headset |
| ATK | ATK N9 Pro (wired) | 373B:11CA | headset |
| ATK | ATK N9 Ultra gen 1 (dongle) | 373B:1204 | headset |
| ATK | ATK N9 Ultra gen 1 (wired) | 373B:1203 | headset |

## audeze.cpp

### Audeze Maxwell battery attribute 0x0CD6 (report 06/07 FF13) (Audeze) - hid_output+input (Write + GetInputReport)

Request: Write 62-byte output report: 06 07 80 05 5A 03 00 D6 0C 00... (9 bytes 06 07 80 05 5A 03 00 D6 0C then zeros).  
Reply: GetInputReport(07) buffer (rolling list of recent replies) scanned for D6 0C 00 00 <percent> with percent<=100; newest wins. No charging flag: charging = true when connected via cable (m.cable).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Audeze | Audeze Maxwell (USB-C cable) | 3329:4B1A | headset |
| Audeze | Audeze Maxwell (USB-C cable variant) | 3329:4B1E | headset |
| Audeze | Audeze Maxwell (2.4 GHz dongle) | 3329:4B19 | headset |
| Audeze | Audeze Maxwell (dongle variant) | 3329:4B18 | headset |
| Audeze | Audeze Maxwell (dongle variant) | 3329:4B29 | headset |
| Audeze | Audeze Maxwell (dongle variant) | 3329:4B28 | headset |

## aula.cpp

### 'BY' 2.4 GHz receiver report 0x13 command 0x4A (AULA / MCHOSE / Redragon Horus Pro keyboards) (AULA, MCHOSE, Redragon, Womier) - hid_output+input

Request: Write 20 bytes: 13 <cmd> <packets> 00... <sum>, byte19 = sum(bytes 0..18)&0xFF. Battery: cmd 4A, byte2 alternates 00 / 01 on each resend (sent&1). Model code: cmd 05 (read-only, M HUB). Battery frame example: 13 4A 00 ... 5D (sum 0x13+0x4A=0x5D) and 13 4A 01 ... 5E.  
Reply: Input report with n>=20, r[0]==13, (r[1]&0x7F)==cmd, bytes 4..18 not all zero (else it's request echo); accept if r[19]==sum(r[0..18])&0xFF OR (MCHOSE) r[19]==0 && r[2]==1 && r[3]==0. Battery: level=r[5] must be 1..100; charging=(r[6]>>4)==1 (AULA 0x01 battery / 0x10 cable; M HUB high nibble charge). Model code: compared (memcmp 6 bytes) at r[5..10], else r[4..9] against table: 03 00 00 00 02 1C G

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AULA, MCHOSE, Redragon, Womier | Compx BY receiver: AULA F75 / F87 Pro / F99, MCHOSE K99 V2/G75 Pro/X75..., Redragon Horus Pro K618RGB-PRO, Womier L65 | 3554:FA09 | keyboard |
| AULA, MCHOSE, Redragon, Womier | Compx BY receiver (same protocol) | 3554:FB40 | keyboard |
| AULA, MCHOSE, Redragon, Womier | MCHOSE own receiver | 41E4:2001 | keyboard |
| AULA, MCHOSE, Redragon, Womier | MCHOSE K87 / K99 receiver (Apple vid, shared with SONiX dongles; accepted only with MCHOSE layout) | 05AC:024F | keyboard |

### AULA HERO 68 Air acknowledged 20-byte frame protocol (FF60:0061) (AULA) - hid_output+input

Request: Message = 56 bytes msg[0]=09, msg[1]=87, msg[4]=01, rest 0 (09 87 00 00 01 00...). Sent as 4 data frames + trailer, each Write of 20 bytes. Header f[0]=09,f[1]=66; 3-bit counter starts at 1 and increments (&7) per host frame: f[2]=05\|(counter&4?80:0), f[3]=index\|(counter&2?80:0), f[4]=type\|(count  
Reply: Keyboard frames: r[0]==09,r[1]==66, type=r[4]&0x7F: 0E data (checksum r[19]==sum(r[1..18]) else dropped without ACK), 07 trailer from keyboard, 00 ACK, 08 host trailer. ACK from host: f[0]=09,f[1]=66,f[2]=r[2],f[3]=r[3],f[4]=r[4]&0x80,f[5]=sum(f[1..4]). Valid ACK from keyboard: (r[4]&0x7F)==00, r[2],r[3] equal to the sent frame's, bit7 of r[4] equal, r[5]==sum(r[1..4]). Reply: first data frame (in

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AULA | AULA HERO 68 Air (8K Wireless Receiver); possibly other AULA keyboards | 372E:106C | keyboard |

### AULA SC580 / SC580X mouse GetDeviceInfo (cmd 30, FF02:0000, 33-byte) (AULA) - hid_output+input

Request: Write 33 bytes: 00 30 00 01 00 ... (req[0]=report id 0, req[1]=30 GetDeviceInfo, req[2]=00 status, req[3]=01 data length-ish/packets; checksum over empty data = 0). Resent every 250 ms. Flush first.  
Reply: Read >=32 bytes (payload form): [0] cmd, [1] status (0 OK, 1 busy -> Sleep up to 300 ms and resend, 2 offline, 3 data error -> resend), [2] packets, [3] data length, [4..30] data, [31]=sum(bytes 4..30)&0xFF. Ignore pushed D1/D2 (power/DPI notification; D1 <online><level><charging>); reply with cmd != 30 => resend (receiver may answer with previous write). On OK with valid checksum data=r[4..30]: d

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AULA | AULA SC580 / SC580X mouse (USB cable) | 088D:062E | mouse |
| AULA | AULA SC580 / SC580X mouse (2.4 GHz receiver) | 089D:062F | mouse |

## aula_mouse.cpp

### AULA X9 Ultra / V9 mouse START(01) battery(1A) END(02) transaction report 04 (AULA) - hid_output+input

Request: Write 64 bytes, r[0]=04, r[3]=cmd, rest 0 (aula_mouse_protocol.h Request): START 04 00 00 01 00...; BATTERY 04 00 00 1A 00...; END 04 00 00 02 00.... Flush first. Write timeouts 150/150/100 ms.  
Reply: IsReply(cmd): size>=8, r[0]==04, r[1]==0, r[2]==0, r[3]==cmd, r[4..7]==0 (battery additionally size>=10). IsHeartbeat: size>=9, r[0]==04, r[1]==AA, r[2]==0, r[3]==AA, r[8] in {00,FF}; linkDown = r[8]==0. ParseBattery: size>=10, IsReply 1A, r[8] in 1..100 (0 = uninitialised cache), r[9]<=2; percent=r[8]; charging=r[9]!=0 (0 battery, 1 charging, 2 full). If linkDown or failure => asleep=true.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AULA | AULA-8K Dongle: AULA X9 Ultra / V9 mice (shown 'AULA wireless mouse (X9 / V9)') | 320F:22A0 | mouse |

## barracuda_pro.cpp

### Razer 'PA' protocol (Barracuda Pro) with remote-enable (Razer) - hid_output+input

Request: 64-byte writes (report id 01). Remote on: 01 80 07 50 41 0E 08 02 E1 01 00...; remote off: same with last byte 00. Query: 01 80 08 50 41 08 08 03 <cmd> 00... ('P'=50,'A'=41); cmd 21 = battery percent, cmd 2A = charging.  
Reply: Read >=17 bytes: [01][80][len]['P']['I'][08][..]; match r[13]==cmd, r[14] in {01,02}, 0<r[15]<=32 -> value r[16]. level>100 or <0 => connected=false (headset off/out of range). charging = (cmd 2A value > 0).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer Barracuda Pro (2.4 GHz receiver) | 1532:053A | headset |

## beitong.cpp

### BEITONG iControl 'get base info' with nibble cipher (XInput-mode receivers) (BEITONG, Betop) - hid_output+input (vendor collection beside XInput)

Request: Write {02, Enc(15)} zero-padded = 02 AD 00 00 ... Cipher: enc(x) = S[x>>4]<<4 \| ((x&0x0F)^0x08), S = 0 A 6 F 1 C 2 9 E 3 7 D 4 B 5 8 (indexed 0..F); applied to every byte after report ID; zero padding plain. Flush first.  
Reply: Read reports (>=5 bytes, 200 ms slices) until r[0]==02 && Dec(r[1])==15 (other frames 02 25 key state, 02 21 sync skipped). Dec inverts: hi = index i where S[i]==x>>4, low = (x&0x0F)^0x08. Plain reply: 02 15 <battery 0..100> 00 <charge state>. level=Dec(r[2]) (>100 rejected); charge=Dec(r[4]); KP40D masks charge&=0x0F; charging = (charge==1).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| BEITONG, Betop | BEITONG KP20 / BTP-KP20 receiver | 20BC:5128 | controller |
| BEITONG, Betop | BEITONG KP40D / BTP-KP40D receiver (untested on hardware) | 20BC:515C | controller |

## bluetooth_identity.h

### Bluetooth duplicate-device helper (no protocol) () - none

Request: none  
Reply: Duplicate if same key, or if existing entry's key does not start with L"bt:" and has the same name (vendor drivers such as AirPods/Galaxy Buds/Rapoo report via Bluetooth).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|

## cherry.cpp

### CHERRY MX 3.0S Wireless vendor channel FF1C (CHERRY) - hid_output+input

Request: Write (Open read/write) 64-byte report: [0]=04 (report ID), [1..2]=checksum LE, [3]=1A, [4]=03, [5]=00,[6]=00,[7]=55, rest 0. Checksum = sum(bytes[3..63]) & 0xFFFF; [1]=sum&0xFF, [2]=(sum>>8)&0xFF -> sum=0x1A+0x03+0x55=0x72 so frame 04 72 00 1A 03 00 00 55 00...  
Reply: Accept input report size>=10 with r[0]==04 and r[3]==1A. r[8]=battery percent (<=100 else asleep=true); r[9]!=0 -> charging (USB powered). No checksum check on reply. graceSec=1800.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| CHERRY | CHERRY MX 3.0S Wireless (USB cable) | 046A:00E3 | keyboard |
| CHERRY | CHERRY MX 3.0S Dongle (2.4 GHz receiver) | 046A:00EA | keyboard |

### CompX 17-byte framing: Cherry XTRFY 1K Mouse Receiver (FF02:0002) (Cherry XTRFY) - hid_output+input

Request: Write 17-byte report: [0]=08, [1]=cmd (03 link status, then 04 GetPower), [2..15]=0, [16]=checksum=(BYTE)(0x55 - sum(bytes0..15)). cmd03: 08 03 00..00 [4A]; cmd04 checksum 0x55-0x0C=0x49. Link query first, power query only if link!=0 or link unanswered.  
Reply: 17-byte frame, r[0]==08, r[1]==cmd, checksum (BYTE)(0x55-sum(0..15))==r[16]. cmd03: connected = r[6]!=0. cmd04: percent=r[6] (if <=100), charging=r[7]!=0, millivolts=(r[8]<<8)\|r[9]. Linked but no power reply -> asleep=true; no reply at all -> nothing shown; not connected -> device claimed, nothing shown. Captured: 08 04 00 00 00 02 5f 00 0f f4 00 00 00 00 00 00 e5 (95%, 4084 mV).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Cherry XTRFY | Cherry XTRFY 1K Mouse Receiver / wireless mouse | 046A:0330 | mouse |

## chimera.cpp

### Chimera V2 (CompX framing on FF02:0002) (Chimera) - hid_output+input

Request: Write 17-byte report: [0]=08,[1]=cmd,[16]=(BYTE)(0x55 - sum(bytes0..15)). cmd 03 (online) then 04 (battery). Request is re-written in a loop until reply or deadline.  
Reply: n>=17, r[0]==08, r[1]==cmd, r[16]==(BYTE)(0x55-sum(r[0..15])). cmd03: r[5]!=0 means online (r.size()>=7). cmd04: r[5]==0x02 connected, percent=r[6] must be 1..100, charging=r[7]!=0, millivolts=(r[8]<<8)\|r[9]. Mouse key chimera:3554:F512.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Chimera | Chimera V2 | 3554:F512 | mouse |

## coolermaster.cpp

### Cooler Master mice vendor status (FF0A, iface 3) (Cooler Master) - hid_output+input

Request: Write({0x00,0x46,0x81,0x00}) = report id 0 then 46 81 00 (zero-padded). Mouse also pushes status on level change.  
Reply: Read until r[0]==47 && r[1]==81 with size>=13. r[2]=model (50=MM712, 70=MM731; cable pids give model by pid), r[10]=percent (accepted 1..100), r[11]!=0 charging, r[12]==0 cable else 2.4 GHz receiver. MM712 verified; MM731 bytes not verified. Cable+dongle duplicate merged by name (charging OR-ed).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Cooler Master | Cooler Master Mice Dongle (MM712 model byte 0x50 / MM731 model byte 0x70) | 2516:01B7 | mouse |
| Cooler Master | Cooler Master MM712 (USB cable) | 2516:0169 | mouse |
| Cooler Master | Cooler Master MM731 (USB cable) | 2516:0167 | mouse |

## corsair.cpp

### Corsair Void/HS70/HS80-family headsets (C9 64) (Corsair) - hid_output+input

Request: Write({0xC9,0x64}) (default 500 ms timeout), after Flush.  
Reply: Read until size>=5 (single read, deadline 1000 ms). r[4]=status: 0 offline (connected=false), 1-2 ok, 4-5 charging. percent=Clamp100(r[2]&0x7F) only when st==1\|\|2\|\|charging (bit7 of r[2]=mic up). Source: Sapd/HeadsetControl.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:1B1C | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:1B27 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A14 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A16 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A17 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A1D | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A1A | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:1B2A | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:1B23 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:1B29 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A55 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A51 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A52 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A38 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A4F | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A2B | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A75 | headset |
| Corsair | Corsair Void/HS-family wireless headset (name from HID product string) | 1B1C:0A56 | headset |

### Corsair Bragi protocol (Virtuoso, Void V2, HS80 MAX, Slipstream receivers) (Corsair) - hid_output+input

Request: GET property: 'Prefixed' framing (tried first): numbered_ ? Write 02 <target> 02 <prop> : Write 00 02 <target> 02 <prop>. 'Plain' framing (newer Slipstream, e.g. 2B00): Write 00 <target> 02 <prop> (report id 0). First framing that answers is remembered per handle. Targets tried in order 09,0A,0B,08   
Reply: Reply bytes (offset o=1 for prefixed, 0 for plain): r[o]==source (0x00 if target 08 else 0x01), r[o+1]==02, r[o+2]=status (0 ok else fail), value = r[o+3] \| r[o+4]<<8 \| r[o+5]<<16 \| r[o+6]<<24 (LE), need n>=o+7. Battery prop 0F value 0..1000: percent=Clamp100((level+5)/10); retried up to 2 more times if level==0 or >1000. Prop 10: charging if ==1 or ==3 (3 full). Prop 12 (target!=08): product i

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:2A08 | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:2A02 | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:0A97 | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:0A64 | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:0A62 | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:0A3E | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:0A3D | other |
| Corsair | Corsair Bragi device (known pid; 2B00 = Slipstream receiver e.g. Scimitar Elite SE Wireless; 1BDC receiver paired Dark Core RGB Pro SE seen via prop 12 = 1B7E) | 1B1C:2B00 | other |
| Corsair | Any other unclaimed 1B1C pid exposing usage page FF42 with 64/65-byte reports | 1B1C:any other | other |

### Corsair CompX 17-byte battery protocol (Sabre V2 Pro) (Corsair) - hid_output+input

Request: Write 17 bytes: [0]=08,[1]=cmd (03 online status, 04 battery),[16]=(BYTE)(0x55 - sum(bytes0..15)).  
Reply: n>=17, r[0]==08, r[1]==cmd, r[16]==checksum of r[0..15]. cmd03: connected=r[6]!=0. cmd04: percent=r[6] (<=100), charging=r[7]!=0, millivolts=(r[8]<<8)\|r[9]. Online but battery query fails -> asleep; not connected -> claimed, not shown.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Corsair | Corsair Sabre V2 Pro Ultralight | 1B1C:2B2A | mouse |

## dareu.cpp

### DAREU Togran protocol (feature report 0A on consumer collection) (DAREU) - hid_feature

Request: SetFeature 65 bytes: [0]=0A,[1]=slot<<4,[2]=len,[3]=class,[4]=cmd, rest 0. Slot list: slot0 len=6 class 00 cmd A0 (0A 00 06 00 A0). Battery: len=4 class 07 cmd 80 (0A <slot<<4> 04 07 80).  
Reply: Poll GetFeature(0A) until size>=11 and (r[1]&0x0F)==2 and r[3]==class and r[4]==cmd. List reply: count=r[7], entries at r[8+3*(slot-1)]: e[0]!=0 present, mouse pid=(e[1]<<8)\|e[2]; slots 1..min(count,5). Battery reply: r[7]=status (1=charging), r[8]=level, r[9]=max (0 -> 100); reject level>max; percent=level*100/max. A980 Pro name for mouse pid 1148, else 'DAREU <pid>'. Via cable when slot 0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| DAREU | DAREU receiver (lists paired mice by slot, up to 5) | 260D:1131 | mouse |
| DAREU | DAREU A980 Pro (USB cable, slot 0) | 260D:1148 | mouse |

### DAREU A84 keyboard (SONiX, SetFeature F6 query) (DAREU) - hid_feature

Request: SetFeature 65 bytes: [0]=00 (report id),[1]=04,[2]=F6, rest 0 (00 04 F6 00...). Then GetFeature(0).  
Reply: Sleep(10); 3 GetFeature(0) reads discarded (Sleep 10 between); then up to 3 reads (Sleep 10 between) until size>=16 and r[15]!=0; r[5]=percent (>100 aborts). No charging flag.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| DAREU | DAREU A84 three-mode keyboard | 260D:0022 | keyboard |

### DAREU EM901X / Sharkoon SGM50W Compx (feature 08 on FF02, input 09 on FF01) (DAREU, Sharkoon) - hid_feature+input

Request: Input handle Open + Flush; feature handle OpenFeatureOnly: SetFeature 17 bytes: 08 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 (checksum 0x49 = 0x55 minus sum of bytes 0..15).  
Reply: Input report size==17, r[0]==09, r[1]==04, r[2]==0, r[6]<=100: percent=r[6], charging=r[7]!=0. No checksum rule established.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| DAREU, Sharkoon | DAREU EM901X (2.4 GHz receiver) | 260D:1074 | mouse |
| DAREU, Sharkoon | DAREU EM901X (USB cable) | 260D:1090 | mouse |
| DAREU, Sharkoon | Sharkoon Skiller SGM50W (not tested on hardware) | 260D:1125 | mouse |

## darkrim.cpp

### DARKRIM framed TLV protocol (FE ... CRC16) (DARKRIM) - hid_output+input

Request: Write report ID 0 + frame: FE seq 10 00 01 00 01 02 00 01 00 <CRC hi><CRC lo>. Header FE seq cmdLE(10 00) type(01) index(00) count(01) lengthLE(02 00) payload(01 00 = battery selector). CRC-16/CCITT-FALSE (init FFFF, poly 1021, MSB-first: crc^=b<<8, 8x crc=(crc<<1)^(crc&0x8000?1021:0)) over the 11 h  
Reply: Frames: r.size()>=11, r[0]==FE, r[1]==seq, r[2]==10, r[3]==00, r[4]==2, r[5]==0, r[6]<=1; len=r[7]\|r[8]<<8, len<=53, len+11<=size; end=9+len; CRC over r[0..end) must equal (r[end]<<8)\|r[end+1]. TLV list from byte 9: [type][size][value]; type 1 size 1, exactly one, (v&0x7F)<=100. percent=v&0x7F, charging=v&0x80. Example reply FE 03 10 00 02 00 00 03 00 01 01 28 96 0D = 40%. Percentage is coarse (

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| DARKRIM | DARKRIM SHADOW receiver (headset) | 3654:6901 | headset |

## darmoshark.cpp

### Darmoshark M3/M3S Telink receiver (feature report 51) (Darmoshark) - hid_feature

Request: SetFeature({0x51, opcode}) (zero-padded): opcode 03 (bond) then 06 (identify). Flush before; each Query deadline min(receiver deadline, 500 ms).  
Reply: Loop: Read(20 ms) - if input >=3 bytes is 54 E4 02 -> abort; GetFeature(0x51) with size>=12, r[0]==51, r[1]==opcode. Bond reply: ReadId(r,3)(LE u16)==248A, ReadId(r,5)==mouse pid, r[7]!=0 (bonded). Identify reply: r[2]==1, ReadId(r,4)==248A, ReadId(r,6)==mouse pid, r[11]<=100 -> percent=r[11]. No charging flag.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Darmoshark | Darmoshark M3 receiver (mouse pid FF12) | 248A:FF30 | mouse |
| Darmoshark | Darmoshark M3S receiver (mouse pid FF18) | 248A:FF31 | mouse |

### Darmoshark M3S Pro on Nordic 1K NRF receiver (Darmoshark) - hid_output+input

Request: Write 65 bytes: [0]=00 id, then 64-byte frame 41 00 81 01 00... with last byte [64]=checksum = (0xA1 - sum(first 63 frame bytes)) & 0xFF (all 64 bytes sum to 0xA1 mod 256).  
Reply: Read until size>=64: r[0]==41, r[2]==8C, r[3]==01, r[63]==(0xA1-sum(r[0..62]))&0xFF, r[6]<=100 -> percent=r[6]. No charging flag.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Darmoshark | Darmoshark M3S Pro (1K NRF Receiver) | 1915:0723 | mouse |

## drivers.h

### PollContext / driver framework (no protocol) () - none

Request: none  
Reply: n/a

| Brand | Model | VID:PID | Kind |
|---|---|---|---|

## eightbitdo.cpp

### 8BitDo D-input / Bluetooth gamepad input report (8BitDo) - hid_input_passive

Request: Passive read. For needsFeature06 models (6009,6003,6006,6001,6101,6000,6100) with featLen>0: GetFeature(0x06) once (read) to enable reports; nothing written.  
Reply: Read(100 ms) up to 600 ms until size>=minLen, r[0] is 01 or 04, and (r[14]&0x7F)<=100: percent=r[14]&0x7F, charging=(r[14]&0x80) && percent<100. via=Bluetooth if path contains '00001124' else '2.4 GHz dongle or USB'. Layout from SDL SDL_hidapi_8bitdo.c. Ultimate 2 (310B/6012/6013) remembers last percent in g_lastUltimate2Pct.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| 8BitDo | 8BitDo Ultimate 2 (Bluetooth/D-input/USB) | 2DC8:6012 | controller |
| 8BitDo | 8BitDo Ultimate 3-mode | 2DC8:202F | controller |
| 8BitDo | 8BitDo Ultimate 3-mode | 2DC8:202E | controller |
| 8BitDo | 8BitDo Ultimate 2C Wireless | 2DC8:301B | controller |
| 8BitDo | 8BitDo Ultimate 2C Wireless | 2DC8:301A | controller |
| 8BitDo | 8BitDo Ultimate 2C Wireless | 2DC8:310A | controller |
| 8BitDo | 8BitDo Pro 3 | 2DC8:6009 | controller |
| 8BitDo | 8BitDo Pro 2 | 2DC8:6003 | controller |
| 8BitDo | 8BitDo Pro 2 | 2DC8:6006 | controller |
| 8BitDo | 8BitDo SN30 Pro | 2DC8:6001 | controller |
| 8BitDo | 8BitDo SN30 Pro | 2DC8:6101 | controller |
| 8BitDo | 8BitDo SF30 Pro | 2DC8:6000 | controller |
| 8BitDo | 8BitDo SF30 Pro | 2DC8:6100 | controller |
| 8BitDo | 8BitDo Ultimate 2 Wireless (2.4G dongle idle) | 2DC8:6013 | controller |
| 8BitDo | 8BitDo Ultimate 2.4G | 2DC8:3012 | controller |
| 8BitDo | 8BitDo Ultimate 2.4G | 2DC8:3013 | controller |
| 8BitDo | 8BitDo Ultimate 2.4G | 2DC8:3109 | controller |
| 8BitDo | 8BitDo Ultimate Bluetooth | 2DC8:6007 | controller |
| 8BitDo | 8BitDo Ultimate 2 Wireless (X-input dongle) | 2DC8:310B | controller |

### 8BitDo vendor telemetry channel (FF7A/FFA0, report 81/02) (8BitDo) - hid_output+input

Request: Write (report ID 81, zero-padded): link: 81 04 20 01; battery: 81 04 21 01 00 00 06; info: 81 04 00 01 (CMD_INFO).  
Reply: Reply input 02 04 04 00 <cmdLo> <cmdHi> ...: accept size>=19 with r[0]==02, r[1]==04, r[4]==cmdLo, r[5]==cmdHi. Link: r[18]!=0 = linked (example 02 04 04 00 20 01 01 00...). Battery (21 01): pct=r[18]&0x7F in 1..100, charging=(r[18]&0x80)&&pct<100 (example 02 04 04 00 21 01 06 00...). Info (00 01, size>=24): internalPid=r[22]\|r[23]<<8; if not 6013 / 3109 -> via USB cable, connected, charging=true

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| 8BitDo | 8BitDo Ultimate 2 Wireless (2.4G dongle in X-input mode) | 2DC8:310B | controller |
| 8BitDo | 8BitDo Ultimate 2 dongle (on dock/idle) | 2DC8:6013 | controller |
| 8BitDo | 8BitDo Ultimate 2.4G dongle idle | 2DC8:3109 | controller |
| 8BitDo | 8BitDo Ultimate 2 (USB cable) | 2DC8:6012 | controller |
| 8BitDo | any 2DC8 product exposing FF7A/FFA0:0001 vendor collection | 2DC8:any | controller |

## endgame.cpp

### Endgame Gear 4K dongle feature A1 protocol (Endgame Gear) - hid_feature

Request: SetFeature 64 bytes: [0]=A1,[1]=cmd,[2]=target, rest 0 (no checksum). Commands: B4 target 00 (battery); 0E target 00 (mouse info); 0F target 01 then 0F target 0F (probe, only after failed B4).  
Reply: GetFeature(A1) size>=20, r[0]==A1, r[1]=status: 01 ok, 03 busy (re-read), 08 / 11 asleep/out of range. B4: percent=r[16] (<=100, no charging flag). 0E: r[16]==67,r[17]==33 (VID 3367 LE) then mouse pid=r[18]\|r[19]<<8 -> name table 1972 OP1w 4k, 1984 OP1w 4k v2, 1968 XM2w 4k, 1982 XM2w 4k v2 (cached per dongle path).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Endgame Gear | Endgame Gear 4K dongle (mice: OP1w 4k pid 1972, OP1w 4k v2 1984, XM2w 4k 1968, XM2w 4k v2 1982) | 3367:1970 | mouse |

## endgame_we.cpp

### Endgame Gear XM2we 17-byte feature/input protocol (Endgame Gear) - hid_feature+input

Request: SetFeature 17 bytes: [0]=08,[1]=op,[2..15]=0,[16]=(BYTE)(0x55 - sum(bytes0..15)). op 04 = battery (08 04 00.. 49), op 03 = radio link (08 03 00.. 4A). Battery queried first.  
Reply: Input report 17 bytes: r[0]==09, r[1]==op, r[2]=r[3]=r[4]=0, sum of all 17 bytes &0xFF==0x55, size r[5] in 1..10, payload=r[6..6+size). op04 payload [percent][charging 0/1]; op03 payload [1=mouse linked]. Valid if battery[0]<=100; percent shown if charging (battery[1]==1) or link[0]==1, else asleep=true.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Endgame Gear | Endgame Gear XM2we (original 2.4 GHz receiver) | 3367:1961 | mouse |

## endorfy.cpp

### Airoha RACE get-battery over vendor FF13 (ENDORFY Viro) (ENDORFY) - hid_output+input

Request: Write 62-byte output report: 06 07 80 05 5A 03 00 D6 0C 00 (zero padded) = [06 report][07 frame length][80 recipient headset][RACE 05 5A len=0003 LE opcode 0CD6 LE role 00 agent].  
Reply: GetInputReport(07) polled; RACE frames after byte 3: 05 <type> <u16le len> <u16le opcode> <payload>; battery = type 0x5D with opcode 0x0CD6, len>=5, r[i+6]==0 (status), percent=r[i+8] (<=100). Skips frames via i+=4+len. No charging flag. A read identical to the pre-query report is ignored (except last read).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ENDORFY | ENDORFY Viro Wireless 2.4 GHz dongle | 3738:0072 | headset |

## eweadn.cpp

### EWEADN (beiying) 64-byte feature report 03 (EWEADN) - hid_feature

Request: SetFeature 64 bytes: [0]=03,[1]=sum,[2]=50,[3]=0,[4]=0,[5]=cmd,[6]=sub, rest 0; sum=(sum of bytes[1..63]) & 0xFF computed with [1]=0 (so [1]=(0x50+cmd+sub)&FF). Commands: 47 00 (checkWirelessOnline, receiver only), 4F 81 (getBasics).  
Reply: GetFeature(03): r[0]==03, size>=8, r[2]==0 (ack ok), r[4]==0 (single packet), len=r[3] >0 and 6+len<=size; data=r[6..6+len). 47 00: data[0]==1 mouse linked (else connected=false, still listed). 4F 81: level=data[0]&0x7F (<=100), charging=data[0]&0x80. Cable pid 1027 skips link query. Key eweadn:<path>.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| EWEADN | EWEADN 2.4G receiver: S7 Max/Pro/Ultra, S9 Max/Pro/Ultra/Ultra+ | 372E:103D | mouse |
| EWEADN | EWEADN S9 Ultra (USB cable) | 372E:1027 | mouse |

## fantech.cpp

### Areson/SinoWealth 17-byte feature report 08 (Fantech Helios Go XD5 / Redragon Invader Pro) (Fantech, Redragon) - hid_feature+input

Request: SetFeature 17 bytes: [0]=08,[1]=04,[2..15]=0,[16]=(BYTE)(0x55 - sum(bytes0..15)) = 08 04 00 ... 00 49.  
Reply: Input reports (size>=6) on any reader, plus GetFeature(08) afterward: parse if r[0]==04 and size>=7: plausible(power=r[5],charge=r[6]) or (r[4],r[5]); or r[1]==04 and size>=8: (r[6] percent, r[7] charging). Plausible: 1<=p<=100, c<=1. checksum ok if size>=17 and sum&FF==0x55 (preferred, stops early). Confirmed on dongle: [6]=percent,[7]=charging. Redragon FA7E: percent=Clamp100(pct*10).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Fantech, Redragon | Fantech Helios Go XD5 (USB-C wired) | 25A7:FA7B | mouse |
| Fantech, Redragon | Fantech Helios Go XD5 (2.4 GHz dongle) | 25A7:FA7C | mouse |
| Fantech, Redragon | Redragon Invader Pro (percent*10, clamped) | 25A7:FA7E | mouse |

## fastpair.cpp

### Google Fast Pair battery broadcast (passive BLE advert watcher) (Jabra, Google Pixel Buds, Sony, JBL, Bose, any Fast Pair earbuds) - ble_advert

Request: none (passive; watcher only listens, nothing is ever sent)  
Reply: data[0] must be 0x00 (version; 3-byte discoverable model-id adverts ignored, n>=2). Then fields with header byte 0bLLLLTTTT: len=hdr>>4, type=hdr&0x0F; if i+1+len>n -> reject; type 3 or 4 (battery, shown/hidden UI) with len>=1: left=Component(d[i+1]), right=Component(d[i+2]) if len>=2, case/box=Component(d[i+3]) if len>=3; other types skipped (i+=1+len). Component(b): level=b&0x7F; charging=(level

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Jabra, Google Pixel Buds, Sony, JBL, Bose, any Fast Pair earbuds | Any Fast Pair earbuds (matched by Bluetooth address, no USB VID/PID); verified on Jabra Elite 8 Active | : | headset |

## finalmouse.cpp

### Finalmouse xpanel vendor GET protocol (ULX / SLX dongles) (Finalmouse) - hid_output+input

Request: Write({outId, 02, 0x80\|cmd, 00}) (zero padded): GET firstGet (ULX 0x15=21 -> 04 02 95 00; SLX 0x39=57 -> 01 02 B9 00) then wake/all cmd 96 (0x60 -> outId 02 E0 00).  
Reply: Input frames: r[0]==inId, r[1]=inner length (min with size-2, >=2), r[2]=command, r[3]=n (min inner-2), payload from r[4]. cmd 5: mV u16 LE (0<mv<5000). cmd 38: [percent<=100][mV LE u16] state of charge (preferred). cmd 37: charging p[0]==1. cmd 36: link p[0] (0 = no link -> asleep). If no SoC: percent from mV via xpanel curve mv {3000,3620,3660,3740,3880,4170,4380} -> pct {0.2,5,10,25,50,75,100},

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Finalmouse | Finalmouse UltralightX dongle (out report 04, in 05, first GET 21) | 361D:0100 | mouse |
| Finalmouse | Finalmouse Starlight X dongle (out 01, in 02, first GET 57) | 361D:0300 | mouse |
| Finalmouse | Finalmouse Starlight X dongle (out 01, in 02, first GET 57) | 361D:0301 | mouse |

## flydigi.cpp

### Flydigi 5A A5 vendor protocol (FFA0:0001) (Flydigi) - hid_output+input

Request: Write({reportId,5A,A5,07,00,00}) (architecture query, reportId 00 Vader / 03 Apex), then Write({reportId,5A,A5,01,02,00}) (info query).  
Reply: Read until reply (after dropping a leading 04 if 04 5A A5) has size>=5, r[0]==5A, r[1]==A5, r[2]==command. 07 reply: modern = r[3]==1 && r[4]==0. 01 reply: size>=12, r[5] must be in model id list, level=r[11]&0x0F (<=5), state=r[11]>>4 (<=2; 1 charging, 2 full), connection=r[6] (modern: <=1, 1=2.4G; legacy: 1 or 2, 2=2.4G; else USB). percent = state==2 ? 100 : level*20; charging=state==1.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Flydigi | Flydigi Vader 5 Pro (report id 0, accepted model id 130) | 37D7:2401 | controller |
| Flydigi | Flydigi Apex 5 (report id 03, model ids 128,129,133,134,135) | 37D7:2501 | controller |

## fractal.cpp

### Fractal Design Scape GET_DEVICE_STATE (report 02) (Fractal Design) - hid_output+input

Request: Write({02, type, 21}) : dongle 02 11 21; headset 02 F1 21 (type 0x11 dongle, 0xF1 headset; cmd 0x21 GET_DEVICE_STATE). Dongle path: dongle query first then headset query (relayed over the air); cable pid: headset query only.  
Reply: Input report n>=24, r[0]==02, r[1]==type, r[2]==21. Dongle reply: r[4]==1 headset linked (else connected=false, listed). Headset reply: percent=r[15] (<=100), charging=r[23]==1 (payload byte 22, observed 1 on USB cable; Adjust Pro itself reads no charging flag). Offsets shifted by one vs WebHID (report id included).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Fractal Design | Fractal Scape 2.4 GHz dongle | 36BC:0001 | headset |
| Fractal Design | Fractal Scape headset (USB-C cable) | 36BC:2001 | headset |

## galaxy_buds.cpp

### Samsung Galaxy Buds SPP status push (RFCOMM) (Samsung) - bt_rfcomm

Request: none (passive). Opens RFCOMM socket (AF_BTH, SOCK_STREAM, BTHPROTO_RFCOMM) non-blocking, connect via SDP service UUID, nothing is written. Services tried in order: {2e73a4ad-332d-41fc-90e2-16bef06523f2} (Buds2+), {00001101-0000-1000-8000-00805f9b34fb} standard SPP (Buds+/Live/Pro), {00001102-0000-10  
Reply: Earbuds push a status frame on connect. Frame (Buds+ and later): FD [size lo][size hi\|flags] [id] [payload] [crc lo][crc hi] DD; size = low 10 bits of 16-bit header = id+payload+crc; header bit 0x2000 = fragment (skipped). Legacy: FE [type][size][id][payload][crc lo][crc hi] EE (len=byte[i+2]). CRC = CRC-16/XMODEM (poly 0x1021, init 0, MSB-first: crc^=b<<8, 8x shift with ^0x1021) over id+payload,

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Samsung | Any paired+connected Bluetooth device whose friendly name contains 'buds' (case-insens.): Buds, Buds+, Live, Pro, Buds2, Buds2 Pro, FE, Core, Buds3/3 Pro/3 FE | *:* | headset |

## gamesir.cpp

### GameSir Nova vendor FF7A 'device info' (01 01) (GameSir) - hid_output+input

Request: Write({00,01,01}) via HidDev::Write: report ID 0 + payload 01 01, zero-padded; preceded by d.Flush().  
Reply: Read loop: ignore reads <19 bytes and any r[0]!=0x01 (unsolicited 'F4 00' state frames skipped). Reply [0]=01, [1..5] receiver address, [10..11] receiver fw, [18]=battery: 0..100 percent, 0xFF = charging (percent stays -1, last value kept); other >100 rejected. via 'USB cable' if pid==100F else '2.4 GHz receiver'. name 'GameSir Nova'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| GameSir | GameSir Nova / Nova 2 / Nova 2 Lite 2.4 GHz receiver with pad linked | 3537:1098 | controller |
| GameSir | GameSir Nova 2 Lite on USB cable | 3537:100F | controller |
| GameSir | GameSir Nova Lite 2 receiver (untested, issue #47) | 3537:1040 | controller |

### GameSir Cyclone 2 vendor FFF0:0040 (0F 03 -> report 12) (GameSir) - hid_output+input

Request: Write({0F,03}) via HidDev::Write (report ID 0x0F, byte 03; read-only, makes pad stream state frames); d.Flush() first.  
Reply: Accept first input report with >=37 bytes where r[0]==0x12 and r[36]<=100 (0x10 event reports carry no battery). percent=r[36]; charging = (r[35]==1) (cable/charging flag). via '2.4 GHz receiver or USB'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| GameSir | GameSir Cyclone 2 (XInput mode, 2.4 GHz receiver or cable; receiver is 0575 while no pad is on) | 3537:100B | controller |

## gamesir_ble.cpp

### GameSir Cyclone Pro BLE base-info (GATT 0x8650/0x865F) (GameSir) - ble_gatt

Request: GATT write of 2 bytes 01 01 to characteristic 0x865F (write-without-response if IsWritableWithoutResponse, else normal) after subscribing notifications (CCCD IsSubscribeToNotification=TRUE) and registering CharacteristicValueChangedEvent. After the read, CCCD is set back to off.  
Reply: 19-byte notification (20 bytes with leading C9 prefix is accepted: n==20 && p[0]==0xC9 -> skip 1). Layout [0..5] MAC, [6..7] hw ver, [8..9] BT ver, [10..11] fw ver, [12..17] build date, [18] battery. v=p[18]: 0xFF -> charging, percent unknown (-1; last known percent kept while charging); v>100 -> rejected; else percent=v, charging=false. Other notification lengths ignored.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| GameSir | GameSir Cyclone Pro (T4cp) 2.4 GHz dongle (XInput 'Full' pad); battery read over the pad's own BLE link named 'GameSir-Cyclone*' | 3537:1015 | controller |

## generic.cpp

### Generic HID battery usage (fallback) (any (Apple Magic devices get 0-100 quirk)) - hid_feature

Request: HidD_GetFeature (Feature caps first) else HidD_GetInputReport (Input caps) with buf[0]=ReportID, buffer length featLen()/inLen(); read-only get.  
Reply: HidP_GetUsageValue for the battery usage. Apple (vid 05AC) and val<=100: percent=val. Else if LogicalMax>LogicalMin: percent=Clamp100((val-LogicalMin)*100/(LogicalMax-LogicalMin)). Else val<=100 -> val. kind from KindFromCollections / GuessKind; key 'hid:VVVV:PPPP', via 'HID'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| any (Apple Magic devices get 0-100 quirk) | Any HID device not claimed and not on page 0x84/0x85/0x0D, with Battery Strength (page 06 usage 20) or Absolute State Of Charge (page 85 usage 65) value cap | *:* | other |

### Windows Bluetooth battery property + Fast Pair broadcast (fallback) (any Bluetooth device) - ble_advert

Request: none (reads cached Windows device property; for headsets passive BLE watcher EnsureBleWatcher/FastPairLookup).  
Reply: percent = BYTE property (0..100). Fast Pair: shown level is lower discharging bud; charging only when every reporting bud charging; detail 'L x%, R y%, case z%' with charging marker.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| any Bluetooth device | Any connected BTHENUM/BTHLE/BTHLEDEVICE device exposing DEVPKEY {104EA319-6EE2-4701-BD47-8DDBF425BBE5},2 (byte battery); headsets additionally get L/R/case from Google Fast Pair BLE adverts via fastpair.cpp | *:* | other |

## glorious.cpp

### Glorious / Hitscan / G-Wolves 'XVI' / WLMouse YING feature report 0x83 (Glorious, Hitscan, G-Wolves, WLMouse) - hid_feature

Request: SetFeature on 65-byte buffer, report ID 0: w[0..64]=0 except w[3]=0x02, w[4]=0x02, w[6]=0x83 (i.e. 00 00 00 02 02 00 83 00...). Then GetFeature(0).  
Reply: r.size()>=9. Protocol check: r[6]==0x83 and (r[1]&0xF0)==0xA0 else not this protocol. Status r[1]: A1 awake, A4 asleep, A0 waking up (retry), others unreachable. r[7]==1 -> charging (always charging on cable pids). r[8]=percent: if r[1]==A1 and r[8]<=100 percent=Clamp100(r[8]?r[8]:1) else asleep=true. via 'USB cable' if isCable(pid) else '2.4 GHz receiver'. Glorious unknown pids use SinowealthKind

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model O Wireless (receiver) | 258A:2022 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model O Wireless (cable) | 258A:2011 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D Wireless (receiver) | 258A:2023 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D Wireless (cable) | 258A:2012 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model O- Wireless (receiver) | 258A:2024 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model O- Wireless (cable) | 258A:2013 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D- Wireless (receiver) | 258A:2025 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D- Wireless (cable) | 258A:2014 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model O 2 Wireless (receiver) | 258A:2033 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D 2 PRO (receiver) | 258A:2034 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D 2 PRO (receiver) | 258A:2036 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Glorious Model D 2 PRO (cable) | 258A:201A | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Other Sinowealth 258A products (e.g. Redragon keyboards) answering the protocol: name from HID product string, kind guessed | 258A:* | other |
| Glorious, Hitscan, G-Wolves, WLMouse | Hitscan Hyperlight X (cable) | 3770:0136 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Hitscan Hyperlight N (cable) | 3770:0194 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | Hitscan Hyperlight (receiver, other pids) | 3770:* | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Max Asym (cable) | 33E4:1619 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves VUK Mini (cable) | 33E4:2119 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX Mini Asym (cable) | 33E4:2619 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX Mini (cable) | 33E4:2708 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX Mini (receiver) | 33E4:2717 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX Mini (cable) | 33E4:2719 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir (cable) | 33E4:3508 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir (receiver) | 33E4:3517 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Asym (cable) | 33E4:3519 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Pro (cable) | 33E4:3608 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Pro (receiver) | 33E4:3617 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Pro (cable) | 33E4:3619 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Max (cable) | 33E4:3708 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Fenrir Max (receiver) | 33E4:3717 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTM Plus (cable) | 33E4:3808 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTM Plus (receiver) | 33E4:3817 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves VUK (cable) | 33E4:3908 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves VUK (receiver) | 33E4:3917 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves WARG (cable) | 33E4:4219 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Lycan (cable) | 33E4:4718 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves Lycan (cable) | 33E4:4719 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus Pro (cable) | 33E4:5219 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Ultra (cable) | 33E4:5308 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Ultra (receiver) | 33E4:5317 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus ACE (receiver) | 33E4:5403 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus ACE (cable) | 33E4:5404 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus (cable) | 33E4:5408 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus (receiver) | 33E4:5417 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus (cable) | 33E4:5418 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTS Plus (cable) | 33E4:5419 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTXU (cable) | 33E4:5608 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTXU (receiver) | 33E4:5617 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTXU (cable) | 33E4:5618 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTXU (cable) | 33E4:5619 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX ACE (receiver) | 33E4:5703 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX ACE (cable) | 33E4:5704 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX (cable) | 33E4:5708 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTX (receiver) | 33E4:5717 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro ACE (receiver) | 33E4:5803 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro ACE (cable) | 33E4:5804 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro (cable) | 33E4:5808 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro (receiver) | 33E4:5817 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Plus ACE (receiver) | 33E4:5903 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Plus ACE (cable) | 33E4:5904 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Plus (cable) | 33E4:5908 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Plus (receiver) | 33E4:5917 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro 2.0 (cable) | 33E4:6808 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Pro 2.0 (receiver) | 33E4:6817 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Lite (receiver) | 33E4:7203 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HSK Lite (cable) | 33E4:7204 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTR (cable) | 33E4:7704 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTR Pro (cable) | 33E4:7708 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTR (receiver) | 33E4:7713 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HTR Pro (receiver) | 33E4:7717 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HT-S2 (cable) | 33E4:7904 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HT-S2 Pro (cable) | 33E4:7908 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HT-S2 (receiver) | 33E4:7913 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves HT-S2 Pro (receiver) | 33E4:7917 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | G-Wolves shared dongle (no specific name, 'G-Wolves wireless mouse') | 33E4:3854 | mouse |
| Glorious, Hitscan, G-Wolves, WLMouse | WLMouse YING 8K receiver | 36A7:A874 | mouse |

## headsetcontrol.cpp

### HeadsetControl CLI bridge (headsetcontrol.exe -b -o json) (any headset supported by Sapd/HeadsetControl) - external_tool

Request: Spawns process (CREATE_NO_WINDOW, stdout+stderr piped, stdin null): "<exe>" -b -o json --timeout 1500 (adds ' --test-device' if env WB_HSC_TEST_DEVICE set).  
Reply: Parses JSON (own mini parser, depth<=32) from first '{': root.devices[] with id_vendor, id_product (hex strings, strtoul base16), battery{status,level}, device (name). status BATTERY_CHARGING -> charging; connected = status in {BATTERY_AVAILABLE, BATTERY_CHARGING}; if connected and level is number >=0 -> percent=Clamp100(level). Entries need id_vendor, id_product and battery object. key 'hsc:VVVV:

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| any headset supported by Sapd/HeadsetControl | Any headset HeadsetControl reports (id_vendor/id_product hex strings from JSON), not already claimed | *:* | headset |

## hyperx.cpp

### HyperX Cloud III Wireless / Cloud II Core Wireless (report 66) (HyperX) - hid_output+input

Request: Write({66,cmd}) with cmd 82 (connected), 8A (charging), 89 (voltage/percent). Report ID 0x66.  
Reply: Reply accepted if size>=5, r[0]==0x66, r[1]==cmd. 82: r[2]!=0 -> connected. If connected: 8A: charging = r[2]==1; 89: if r[4]<=100 percent=r[4], millivolts=(r[2]<<8)\|r[3]. If 82 reply not received -> device not reported. Name Cloud II Core Wireless for pids 069F/0995 else Cloud III Wireless; via '2.4 GHz receiver'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud III Wireless | 03F0:05B7 | headset |
| HyperX | HyperX Cloud III Wireless (hardware verified) | 03F0:0C9D | headset |
| HyperX | HyperX Cloud II Core Wireless | 03F0:069F | headset |
| HyperX | HyperX Cloud II Core Wireless | 03F0:0995 | headset |

### HyperX Cloud III S Wireless (report 0C) (HyperX) - hid_output+input

Request: Write({0C,02,03,01,00,cmd}) report ID 0x0C; cmd 02 (connection), 06 (battery %), 48 (charge state).  
Reply: Match: size>=7, r[0]==0x0C, r[5]==cmd, r[6]!=0xFF (FF=invalid). 02: connected = r[6]==2. 06: percent=r[6] if <=100. 48: r[6]==0 discharging, 1 charging, 2 full; charging = r[6]==1\|\|r[6]==2. Not connected -> returned with connected=false.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud III S Wireless | 03F0:06BE | headset |
| HyperX | HyperX Cloud III S Wireless | 03F0:02CC | headset |

### HyperX Cloud II Wireless (HP) report 06 FF BB (HyperX) - hid_output+input

Request: Write({06,FF,BB,cmd}) report ID 0x06; cmd 02 (battery), 03 (charging).  
Reply: Match size>=8, r[0]==06, r[1]==FF, r[2]==BB, r[3]==cmd. 02: percent=r[7] (reject >100), millivolts=(r[5]<<8)\|r[6]. 03: charging=r[4]==1.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud II Wireless | 03F0:0696 | headset |
| HyperX | HyperX Cloud II Wireless | 03F0:018B | headset |
| HyperX | HyperX Cloud II Wireless | 03F0:0D93 | headset |

### HyperX Cloud II Wireless (Kingston) / Cloud Flight S: 62-byte frame BB (HyperX) - hid_output+input

Request: Write({06,00,02,00,9A,00,00,68,4A,8E,0A,00,00,00,BB,cmd,00}) (17 bytes, report ID 0x06, zero-padded to 62); cmd 02 battery, 03 charging.  
Reply: Match size>=8, r[0]==0x0B, r[2]==BB, r[3]==cmd. 02: percent=r[7] (<=100 else reject). 03: charging=r[4]==1. Name: Cloud Flight S for 16EA/16EB else Cloud II Wireless. No connected flag.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud II Wireless (Kingston) | 0951:1718 | headset |
| HyperX | HyperX Cloud Flight S (issue #348, hardware confirmation pending) | 0951:16EA | headset |
| HyperX | HyperX Cloud Flight S | 0951:16EB | headset |

### HyperX Cloud Alpha Wireless (21 BB) (HyperX) - hid_output+input

Request: Write({21,BB,cmd}) report ID 0x21; cmd 03 (link), 0C (charging), 0B (battery).  
Reply: Match size>=4, r[0]==0x21, r[2]==cmd. 03: r[3]==0x01 -> offline (connected=false), else connected. 0C: charging=r[3]==1. 0B: percent=r[3] if <=100.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud Alpha Wireless | 03F0:098D | headset |

### HyperX Cloud Alpha 2 Wireless (52 01 / 50 02) (HyperX) - hid_output+input

Request: Write({52,01}) link; Write({50,02}) battery (report ID = first byte).  
Reply: Reply [cmd+1][sub]..., match size>=8, r[0]==cmd+1, r[1]==sub. 52 01: r[2]!=0 connected. 50 02: r[2]=percent (<=100), r[3]==1 charging, millivolts=r[6]\|(r[7]<<8).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud Alpha 2 Wireless | 03F0:08BE | headset |

### HyperX Pulsefire Haste 2 family (52 01 / 50 02, NGENUITY) (HyperX) - hid_output+input

Request: Write({52,01}) link; Write({50,02}) battery; 64-byte output reports (first byte = report ID).  
Reply: Reply match size>=8, r[0]==cmd+1, r[1]==sub. Link 53 01 <linked at r[2]>; battery 51 02 <percent r[2]> <charge r[3]> .. .. <mV lo r[6]> <mV hi r[7]>. linked = !linkKnown \|\| r[2]!=0 (missing link reply is not an error; battery decides). Battery accepted if linked and r[2]<=100. percent=r[2]; charging = r[3]==1\|\|r[3]==2; millivolts=r[6]\|(r[7]<<8). Noise reports 44 xx, 45 xx, FB xx skipped. Read

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Pulsefire Haste 2 Core Wireless (tested) | 03F0:0AB5 | mouse |
| HyperX | HyperX Pulsefire Haste 2 Wireless dongle (untested) | 03F0:0D97 | mouse |
| HyperX | HyperX Pulsefire Haste 2 Wireless (tested) | 03F0:0F98 | mouse |
| HyperX | HyperX Pulsefire Haste 2 Mini (tested) | 03F0:0DA0 | mouse |

### HyperX Cloud Flight (21 FF 05 voltage) (HyperX) - hid_output+input

Request: Write({21,FF,05}) report ID 0x21.  
Reply: Accept first report with size>=5 (no id/cmd match). mv=(r[3]<<8)\|r[4]. mv>0x100B -> charging (no percent); else if mv<=3648 percent=Clamp100((int)(0.00125*mv)); else if mv>3975 percent=100; else percent=Clamp100(lround(0.00000002547505*mv^4 - 0.0003900299*mv^3 + 2.238321*mv^2 - 5706.256*mv + 5452299.0)). millivolts=mv.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | HyperX Cloud Flight | 0951:16C4 | headset |
| HyperX | HyperX Cloud Flight | 0951:1723 | headset |
| HyperX | HyperX Cloud Flight | 0951:1749 | headset |
| HyperX | HyperX Cloud Flight (HP) | 03F0:0E90 | headset |

### HyperX Cloud Stinger Core Wireless / Cloud Core Wireless DTS (feature report FF) (HyperX) - hid_feature

Request: SetFeature (report ID FF) connection: FF 07 00 FD 04 00 00 02 82 03 05 29 0F 00 00 03 68 10 00 00. SetFeature battery: FF 07 00 FD 04 0C F1 02 01 04 F0 0C. Each followed by Sleep(20) then GetFeature(0xFF).  
Reply: Need >=13 bytes. Connection reply: connected = r[11]==0x01 (3 when off on 173F). Battery reply expected FF 12 05 (r[0]==FF,r[1]==12,r[2]==05); code=r[9]: 03 discharging, 05 charging, 06 full (others ignored); millivolts=r[11]\|(r[12]<<8). percent: full->100 else Interpolate(mv, table, kPct, 11) with kPct={100,90,80,70,60,50,40,30,20,10,0}; charging mV table {4130,4090,4050,4000,3967,3946,3930,3916

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| HyperX | Cloud Stinger Core Wireless (PlayStation receiver, verified) | 03F0:0A93 | headset |
| HyperX | Cloud Stinger Core Wireless DTS receiver | 03F0:0A8E | headset |
| HyperX | Cloud Stinger Core Wireless (original Kingston receiver) | 0951:170B | headset |
| HyperX | Cloud Stinger Core Wireless (Kingston PlayStation receiver, verified) | 0951:1713 | headset |
| HyperX | HyperX Cloud Core Wireless DTS (Kingston, verified) | 0951:173F | headset |

## jabra.cpp

### Jabra GN Protocol (GNP) battery over vendor FF00 (Jabra) - hid_output+input

Request: Write({05,dst,00,seq,46,cls,op}) report ID 05, 64 bytes zero-padded: [05][dst][src 00][seq][40\|len=46][class][op]. Battery query class 0x12 op 0x02; name query class 0x02 op 0x00. dst: 0x08 headset on own USB cable, 0x04 headset behind Link dongle (0x01 = dongle itself, not used). Order: known addr  
Reply: Accept report with n>=7, r[0]==05, r[1]==00, r[2]==dst, r[3]==seq, (r[4]&0xC0)==0xC0. r[5]==0xFE -> NAK, reason r[6] (F3 = peer offline). Else need r[5]==cls, r[6]==op, len=r[4]&0x3F >=6 and len+1<=size; payload = r[7 .. len+1). Battery payload [flags][level]: charging = flags&1 (bit7 = per-unit levels follow, level is combined), percent=level if <=100. Name payload [n][n UTF-8 bytes]. Dongle NAK 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Jabra | Any Jabra product pid with FF00 GNP collection except DECT bases (Engage 65/75, PRO 9xx, GO 6400, Link 400, NXT UC-7500, H40: pids 1000,1016,1017,1018,1021,1022,1023,1037,1038,1039,1041,1042,1043,1110,1112,1113,1118,111A,111B,111D,111E,111F,1120,1121,1122,1123,1124,1126,1131,1132,1133,1134,1135,1136,1140,1141,1142,1146,1147,1148,114A,114B,114C,114D,114E,114F,1150,1151,A700-A706,AE60,AE62,AE63 skipped) | 0B0E:* | headset |
| Jabra | Jabra Link 390 dongle with Evolve3 75 (verified) | 0B0E:2E51 | headset |
| Jabra | Jabra Evolve3 75 on its USB cable (verified) | 0B0E:2548 | headset |

## jbl.cpp

### JBL Quantum HIDV1 (GET 68 link / GET 49 battery) (JBL) - hid_feature

Request: HidDev::GetFeatureByte(0x68) then GetFeatureByte(0x49): numbered 2-byte feature GET (report id, value byte) on a read-only handle; no SetFeature/Write.  
Reply: Reply's first byte must equal the id asked for (firmware answers unimplemented id with the previous implemented one). linked (id 0x68) must be ==1; percent (id 0x49) must be <=100 -> percent directly. via '2.4 GHz receiver'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| JBL | JBL Quantum 350 Wireless | 0ECB:206B | headset |
| JBL | JBL Quantum 610 Wireless (captured on real dongle) | 0ECB:205C | headset |
| JBL | JBL Quantum 360 Wireless | 0ECB:2115 | headset |

### JBL Quantum HIDV3 (feature 88, input 86, battery feature 000D) (JBL) - hid_output+input

Request: SetFeature({88,00,DD,01,00,01,00,02,00,0D,00}) = [88][00 DD][01 00][01][00][02 00][feature lo 0D][feature hi 00]; identifier DD00 = device itself, command 0001 = get device info, 1 packet, index 0, payload = 2-byte feature id 000D. d.Flush() first.  
Reply: Read input report (86): need >=16 bytes and r[0]==86,r[1]==00,r[2]==DD,r[3]==01,r[4]==00,r[5]==01; r[10]&0x80 = error status (bit 15 of status) -> fail; r[11]==0D && r[12]==00 (feature id) else skip; r[13]==0&&r[14]==0 (size 0) skip; info=r[15]: percent=info&0x7F (must be <=100), charging=(info&0x80)!=0. Layout [86][00 DD][01 00][01][00][len lo][len hi][status lo][status hi][feat lo][feat hi][size

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| JBL | JBL Quantum 650 Wireless (2.4 GHz dongle) | 0ECB:2125 | headset |
| JBL | JBL Quantum 650 Wireless (USB cable) | 0ECB:2126 | headset |
| JBL | JBL Quantum 650X Wireless (2.4 GHz dongle) | 0ECB:213B | headset |
| JBL | JBL Quantum 650X Wireless (USB cable) | 0ECB:213D | headset |
| JBL | JBL Quantum 950 Wireless (2.4 GHz dongle) | 0ECB:2127 | headset |
| JBL | JBL Quantum 950 Wireless (USB cable) | 0ECB:2128 | headset |
| JBL | JBL Quantum 950X Wireless (2.4 GHz dongle) | 0ECB:213E | headset |
| JBL | JBL Quantum 950X Wireless (USB cable) | 0ECB:2140 | headset |
| JBL | JBL Quantum 520 Wireless (2.4 GHz dongle) | 0ECB:218D | headset |
| JBL | JBL Quantum 520 Wireless (USB cable) | 0ECB:218E | headset |
| JBL | JBL Quantum 520X Wireless (2.4 GHz dongle) | 0ECB:21A7 | headset |
| JBL | JBL Quantum 520X Wireless (USB cable) | 0ECB:21A9 | headset |
| JBL | JBL Quantum 850 Wireless (2.4 GHz dongle) | 0ECB:219A | headset |
| JBL | JBL Quantum 850 Wireless (USB cable) | 0ECB:219B | headset |

## keychron.cpp

### Keychron Launcher mice 'classic' / 8K nordic (01 / 41 queries) (Keychron) - hid_output+input

Request: Write 65 bytes: 00 <cmd> 00 81 <sub=01> 00... <checksum at byte 64>; payload 64 bytes [cmd][00][81][sub][0...], payload[63] = (BYTE)(0xA1 - sum(payload[0..62])); sent as 65 bytes with report ID 0 prefix (hid.h: unnumbered), e.g. 01 request checksum 1E, 41 request DE, 40/00 request E0. First cmd 0x01  
Reply: Read >=13 bytes, match r[0]==cmd && r[3]==sub (report ID 0 stripped). From 01 reply r1: tag=r1[6]\|r1[7]<<8 (mouse vendor id); if tag==0x3434 && r1[11]<=100: percent=r1[11], charging=r1[10]!=0 (classic M4). Else send 41: if r[10]<=3 && r[11]<=100: percent=r[11], charging=r[10]==1 (8K on receiver; state 1 charging, 3 treated as 0; layout [41][..][..][01][..][max rate][..]..[state][battery %][profil

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron mice (e.g. M4, M5 8K, G6 HE 8K on TurboLink 8K receiver; 3434 vendor products with 65/65 vendor collection) over receiver or cable | 3434:* | mouse |

### Keychron 4K mice (Launcher '4k', FF0A:0001) (Keychron) - hid_output+input

Request: Write 00 01 00 81 01 ... (cmd 01 detection), then 00 41 00 81 01 ... checksum E: payload 64 bytes [cmd][00][81][sub][0...], payload[63] = (BYTE)(0xA1 - sum(payload[0..62])); sent as 65 bytes with report ID 0 prefix (hid.h: unnumbered), e.g. 01 request checksum 1E, 41 request DE, 40/00 request E0. Na  
Reply: 41 reply: [41][..][..][01][..][state r[5]][battery r[6]][profile]..[max rate]; accept r[6] in 1..100; percent=r[6], charging=r[5]!=0. 40/00 reply bytes 4/5 = paired mouse product id (LE) -> name via Name4k table (0620 M3 mini 4K, 0621 M4 4K, 0622 M3 mini 4K, 0624 M6 4K, 07A0 M3 4K).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron 4K Link receiver (example id) | 3434:D038 | other |
| Keychron | Paired mouse product id: Keychron M3 mini 4K | 3434:0620 | mouse |
| Keychron | Keychron M4 4K | 3434:0621 | mouse |
| Keychron | Keychron M3 mini 4K | 3434:0622 | mouse |
| Keychron | Keychron M6 4K | 3434:0624 | mouse |
| Keychron | Keychron M3 4K | 3434:07A0 | mouse |

### Keychron keyboards via Link receiver / cable (KC_GET_BATTERY patch, raw HID FF60:61) (Keychron) - hid_output+input

Request: Write 33 bytes: 00 <cmd> 00*31 (report ID 0 + 32 bytes). First B2 (receiver state, 300 ms), then A4 (battery; 400 ms, repeated once because first request after idle is lost). Without receiver (keyboard answers B2 with VIA 'unhandled' FF) A4 sent directly (400 ms). d.Flush() before each.  
Reply: Read >=8 bytes with r[0]==cmd. B2 reply [B2][slots] then per slot (5 bytes from r[2]) [vid lo][vid hi][pid lo][pid hi][connected]; slots capped at 5; picks first slot with vid==0x3434 && connected -> kbPid. A4 reply [A4][percent r[1]][mV lo r[2]][mV hi r[3]][r[4]: 0 on battery / 1 charging / 2 full][transport][model]. Reject r[1]>100. percent=r[1], millivolts=r[2]\|(r[3]<<8), charging=r[4]==1. via

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron Link receiver (keyboards behind it, slot vid must be 3434) | 3434:D030 | keyboard |
| Keychron | Keychron K5 Max (kbPid 0A50-0A58 range -> 'Keychron K5 Max') | 3434:0A50 | keyboard |
| Keychron | Other Keychron keyboards with patched QMK firmware, direct on cable | 3434:* | keyboard |

### Keychron Nape Pro trackball (ZMK, raw HID FF60:0061, B2 / A7 31) (Keychron) - hid_output+input

Request: Write 33 bytes: 00 B2 00... (receiver slots; only for D026), then 00 A7 31 00...; report ID 0 + 32 bytes; d.Flush() first.  
Reply: RawQuery returns report whose first bytes equal request bytes (n >= cmd.size()+2; other notifications skipped). B2 reply needs >=17 bytes; slots at bytes 2/7/12: vid BE16, pid BE16, status; Nape present if pid ((r[off+2]<<8)\|r[off+3])==0x4004 and connected r[off+4]==1. A7 31 reply: r[2]=percent (<=100), r[3]!=0 charging. via 2.4 GHz receiver / USB cable. key 'keychron:nape'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron Link-KM 2.4 GHz receiver (Nape Pro in slot, paired mouse product id 4004) | 3434:D026 | other |
| Keychron | Keychron Nape Pro on USB cable | 3434:0440 | mouse |

### Keychron 1K receiver legacy (feature report 0x51, usage page 0x8C) (Keychron) - hid_feature

Request: SetFeature({51,06}) (report 0x51, cmd 06 = device status), padded to report length.  
Reply: Poll GetFeature(0x51) up to 5 times with Sleep(40) before each (~200 ms). Accept r.size()>=13, r[0]==51, r[1]==06, r[2]==01 (ok), vid (r[4]\|r[5]<<8)==0x3434, r[11]<=100. mouse pid = r[6]\|(r[7]<<8) (e.g. D033 for M3). percent=r[11], charging=r[12]==1. Reply layout [51][06][01][00][vid lo][vid hi][pid lo][pid hi][..][..][..][battery %][charging 01]. key 'keychron:<mousePid>'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron 1K 2.4 GHz receiver Type-A | 3434:D030 | other |
| Keychron | Keychron 1K receiver Type-C | 3434:D031 | other |
| Keychron | Keychron M3 (mouse) | 3434:D032 | mouse |
| Keychron | Keychron M3 (mouse, verified) | 3434:D033 | mouse |
| Keychron | Keychron M1 | 3434:D035 | mouse |
| Keychron | Keychron M3 mini | 3434:D036 | mouse |
| Keychron | Keychron M3 mini | 3434:D03E | mouse |
| Keychron | Keychron M2 | 3434:D03B | mouse |
| Keychron | Keychron M2 mini | 3434:D03D | mouse |
| Keychron | Keychron M6 | 3434:D03F | mouse |
| Keychron | Keychron M7 | 3434:D044 | mouse |

### Keychron Ultra-Link 8K receiver (Launcher '8k', FFC1:0001, B5/B3) (Keychron) - hid_output+input

Request: UltraQuery: d.Flush(); Write({B5,03}) (receiver slots) then Write({B3,06}) (mouse base info); report ID = first byte.  
Reply: Accept input report n>=21 with r[1]==cmd (r[0] is the report ID). B5 03 slots at r[3],r[8],r[13] (vid LE16, pid LE16, status x3): connected if (r[off]\|r[off+1])!=0 && r[off+4]!=0. B3 06: power byte r[20] (payload byte 19): percent=power&0x7F (reject <1 or >100), charging=(power&0x80)!=0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Keychron | Keychron Ultra-Link 8K receiver (8K mice) | 3434:D028 | mouse |

## kysona.cpp

### Kysona / Pulsar / ATK-VXE / Compx report 08 (17-byte checksummed) (Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx) - hid_output+input

Request: Write 17 bytes: [08][cmd][0 x14][checksum]; checksum = (BYTE)(0x55 - sum(bytes 0..15)). cmd 03 = online status, cmd 04 = battery. d.Flush() before each. Report ID 08.  
Reply: Accept read >=17 bytes with r[0]==08, r[1]==cmd, r[16]==checksum(r). cmd03: connected = r[6]!=0. cmd04: percent=r[6] if <=100, charging=r[7]!=0, millivolts=(r[8]<<8)\|r[9], connected=true. Online but no battery reply -> asleep=true (keep last value). Not connected -> product claimed and break (no entry). Cable if G-Wolves cable pid, HECATE D3FA/D3FC/D3FD, or 3554 F55E/F58C/F58F/F506; else '2.4 GHz

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Redragon M916 Pro 1K / M913 / G49 receiver | 3554:F55D | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Redragon receiver | 3554:F5D5 | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Redragon mouse on cable | 3554:F55E | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | ATK VXE Dragonfly R1 receiver | 3554:F58A | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | VXE R1 cable (keyed as F58A) | 3554:F58C | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | VXE R1 receiver | 3554:F58E | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | VXE R1 cable (keyed as F58E) | 3554:F58F | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | VXE R1 receiver (verified) | 3554:F505 | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | VXE R1 cable (keyed as F505) | 3554:F506 | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Other Kysona / Pulsar / ATK / VXE mouse dongles on 3554 (except FA09, FB40 which are AULA/MCHOSE keyboard receivers and skipped) | 3554:* | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | ATK wireless mice dongles (skipped: 11CA,11CB,1203,1204,1178) | 373B:* | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Hitscan Hyperlight (1K receiver 3770:0200 verified) | 3770:* | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | G-Wolves models on this protocol (e.g. Fenrir Asym; names via GWolvesModelName, cables via GWolvesIsCable) | 33E4:* | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | Pulsar XS-1 generation (8K dongle 3710:5406 verified) | 3710:* | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | HECATE mouse dongle | 35BB:D3FB | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | HECATE mouse cable | 35BB:D3FA | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | HECATE mouse cable | 35BB:D3FC | mouse |
| Kysona, Pulsar, ATK, VXE, Redragon, G-Wolves, Hitscan, HECATE, Compx | HECATE mouse cable | 35BB:D3FD | mouse |

## lamzu.cpp

### LAMZU Aurora 'IsNewProtocol' feature-report status query (cmd 0x83) (LAMZU) - hid_feature

Request: SetFeature, 65 bytes (report ID 0): 00 00 00 02 02 00 83 then zeros (req[3]=0x02, req[4]=0x02, req[6]=0x83; rest 0). Header comment shows it without the report-ID byte as [00][00][02][02][00][83].  
Reply: Sleep(100) then GetFeature(0x00) (r[0]=report ID, size>=10). Accepted if r[1]==A1 && r[4]==02 && r[6]==83 -> charging=r[7], percent=r[8]; else (report-ID-less variant) r[0]==A1 && r[3]==02 && r[5]==83 -> charging=r[6], percent=r[7]; else skipped. percent>100 rejected. charging = (value==1). connected = pct>0 \|\| cable; pct==0 from a dongle = mouse not linked/off (percent left unset). Name via Mod

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| LAMZU | LAMZU Maya X (USB cable) | 373E:001C | mouse |
| LAMZU | LAMZU Maya X (2.4 GHz receiver) | 373E:001D | mouse |
| LAMZU | LAMZU Maya X (2.4 GHz receiver) | 373E:001E | mouse |
| LAMZU | LAMZU Maya X V2 (2.4 GHz receiver) | 373E:0016 | mouse |
| LAMZU | LAMZU Maya X V2 (USB cable) | 37B0:001F | mouse |
| LAMZU | LAMZU Tachi (USB cable) | 37B0:0005 | mouse |
| LAMZU | LAMZU Tachi (2.4 GHz receiver) | 37B0:000B | mouse |
| LAMZU | LAMZU Tachi (2.4 GHz receiver) | 37B0:000C | mouse |
| LAMZU | LAMZU Tachi Lite (USB cable) | 37B0:001C | mouse |
| LAMZU | LAMZU Tachi Lite (2.4 GHz receiver) | 37B0:001E | mouse |
| LAMZU | LAMZU Inca (USB cable) | 37B0:0009 | mouse |
| LAMZU | LAMZU Inca (2.4 GHz receiver) | 37B0:000F | mouse |
| LAMZU | LAMZU Inca (2.4 GHz receiver) | 37B0:0010 | mouse |
| LAMZU | LAMZU Maya (USB cable) | 37B0:0011 | mouse |
| LAMZU | LAMZU Maya (2.4 GHz receiver) | 37B0:0013 | mouse |
| LAMZU | LAMZU Maya (2.4 GHz receiver) | 37B0:0015 | mouse |
| LAMZU | LAMZU Paro (USB cable) | 37B0:0007 | mouse |
| LAMZU | LAMZU Paro (2.4 GHz receiver) | 37B0:000D | mouse |
| LAMZU | LAMZU Paro (2.4 GHz receiver) | 37B0:000E | mouse |
| LAMZU | LAMZU Thorn (USB cable) | 37B0:0017 | mouse |
| LAMZU | LAMZU Thorn (2.4 GHz receiver) | 37B0:0019 | mouse |
| LAMZU | LAMZU Thorn (2.4 GHz receiver) | 37B0:001B | mouse |
| LAMZU | LAMZU Thorn V2 (USB cable) | 37B0:0021 | mouse |
| LAMZU | LAMZU Thorn V2 (2.4 GHz receiver) | 37B0:0003 | mouse |
| LAMZU | LAMZU Thorn V2 (2.4 GHz receiver) | 37B0:0023 | mouse |
| LAMZU | LAMZU Thorn V2 (USB cable) | 37B0:0030 | mouse |
| LAMZU | LAMZU Thorn V2 (2.4 GHz receiver) | 37B0:0032 | mouse |
| LAMZU | LAMZU Thorn V2 (USB cable) | 37B0:0040 | mouse |
| LAMZU | LAMZU Atlantis OG Champion (USB cable) | 37B0:0025 | mouse |
| LAMZU | LAMZU Atlantis OG Champion (2.4 GHz receiver) | 37B0:0027 | mouse |
| LAMZU | LAMZU Atlantis Mini (USB cable) | 37B0:0028 | mouse |
| LAMZU | LAMZU Atlantis Mini (2.4 GHz receiver) | 37B0:002B | mouse |
| LAMZU | LAMZU Atlantis Mini (2.4 GHz receiver) | 37B0:002A | mouse |
| LAMZU | LAMZU Atlantis Mini (USB cable) | 37B0:003E | mouse |
| LAMZU | LAMZU Atlantis Mini (2.4 GHz receiver) | 37B0:003F | mouse |
| LAMZU | LAMZU Maya M (USB cable) | 37B0:002C | mouse |
| LAMZU | LAMZU Maya M (USB cable) | 37B0:0052 | mouse |
| LAMZU | LAMZU Maya X (USB cable) | 37B0:003A | mouse |
| LAMZU | LAMZU Maya X (2.4 GHz receiver) | 37B0:003B | mouse |
| LAMZU | LAMZU Maya X (USB cable) | 37B0:0044 | mouse |
| LAMZU | LAMZU Maya (USB cable) | 37B0:003C | mouse |
| LAMZU | LAMZU Maya (USB cable) | 37B0:0050 | mouse |
| LAMZU | LAMZU Orcus (USB cable) | 37B0:0042 | mouse |
| LAMZU | LAMZU Orcus (USB cable) | 37B0:0056 | mouse |
| LAMZU | LAMZU Mini (USB cable) | 37B0:0046 | mouse |
| LAMZU | LAMZU Mini (2.4 GHz receiver) | 37B0:0054 | mouse |
| LAMZU | LAMZU wireless mouse, generic name (USB cable id) | 37B0:0034 | mouse |
| LAMZU | LAMZU wireless mouse, generic name (USB cable id) | 37B0:0038 | mouse |
| LAMZU | any other unclaimed 373E PID with a 65-byte feature collection: generic 'LAMZU wireless mouse' (receiver) | 373E:any | mouse |
| LAMZU | any other unclaimed 37B0 PID with a 65-byte feature collection: generic 'LAMZU wireless mouse' (receiver) | 37B0:any | mouse |

## logitech.cpp

### Logitech HID++ 2.0 (and HID++ 1.0 fallback) battery features (Logitech, Logitech G) - hid_output+input (HID++ short 0x10 / long 0x11 reports, Write + Read on separate short and long collections)

Request: Message [report][devidx][b2][b3][params...] zero padded; report 0x11 20 bytes if a long collection exists (else 0x10 7 bytes); b3 = (fn<<4)\|0x0D (SW id 0x0D). Sequence: (1) ping root feature fn1: devidx 00 1D 00 00 5A (0x00, 0x10\|0x0D, params 00 00 5A), timeout 400 ms, sent to idx FF first if not   
Reply: Reply matched when r[0] in {10,11}, r[1]==idx and r[2]==b2 && r[3]==b3 (params = r[4..]); error replies: r[2] in {FF (HID++2.0), 8F (HID++1.0)} && r[3]==b2 && r[4]==b3, error code r[5]. Ping ok if p[0]>=2 (protocol major>=2); err==0x01 'invalid sub id' => HID++1.0 device. 0x1004: p[0]=state of charge, p[1]=level flags, p[2]=status; soc 1..100 -> percent; else level bits 8=>100%/Full, 4=>60%/Good, 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Logitech, Logitech G | any Logitech receiver (Unifying/Bolt/Lightspeed/Nano) with HID++ collections: up to 6 paired devices, indices 1-6 | 046D:any | other |
| Logitech, Logitech G | any Logitech wired/Bluetooth device answering HID++ 2.0 ping on index FF (mice, keyboards, headsets, gamepads) | 046D:any | other |
| Logitech, Logitech G | Logitech PRO X3 SUPERSTRIKE LIGHTSPEED dongle (passthrough, single device at index 1; FF43:0301/0302 collections) | 046D:C54F | mouse |
| Logitech, Logitech G | Logitech G headset G533 (headset voltage curve) (PID only selects ADC voltage->% table) | 046D:0A66 | headset |
| Logitech, Logitech G | Logitech G headset G535 (PID only selects ADC voltage->% table) | 046D:0AC4 | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0A5C | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0A89 | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0A5B | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0A87 | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0AB5 | headset |
| Logitech, Logitech G | Logitech G headset G633/G933 family (PID only selects ADC voltage->% table) | 046D:0AFE | headset |
| Logitech, Logitech G | Logitech G headset PRO X headset curve (PID only selects ADC voltage->% table) | 046D:0AA7 | headset |
| Logitech, Logitech G | Logitech G headset PRO X headset curve (PID only selects ADC voltage->% table) | 046D:0AAA | headset |
| Logitech, Logitech G | Logitech G headset PRO X headset curve (PID only selects ADC voltage->% table) | 046D:0ABA | headset |
| Logitech, Logitech G | Logitech G headset PRO X headset curve (PID only selects ADC voltage->% table) | 046D:0AFB | headset |

## logitech_g435_0adf.cpp

### Logitech G435 LIGHTSPEED 046D:0ADF CRC-16 framed vendor protocol (PA/OTA GET_BATTERY, millivolts) (Logitech G) - hid_output+input

Request: Write, report ID 00 + 64-byte frame. Frame(cmd,body): f[0]=cmd, f[1]=body length, f[2]=CRC lo, f[3]=CRC hi, f[4..]=body, zero padded to 64; CRC = CRC-16/XMODEM (poly 0x1021, init 0, MSB first, no reflection/xorout) over all 64 bytes with f[2],f[3]=0. Session: (1) cmd 84 body 01 (50 ms); guard destru  
Reply: Scan every input report for pattern data[i]=00,data[i+1]=07,data[i+2]=00,data[i+3]=06,data[i+5]=00 (data[i+4]=seq ignored); mV = data[i+6] \| data[i+7]<<8, valid 2500..4500 else ignored. Percent = piecewise-linear (rounded) over mV {4200,4150,4100,4050,4000,3950,3900,3850,3800,3750,3700,3650,3600,3550,3500,3400} -> {100,95,90,85,80,75,70,62,55,45,35,25,15,10,5,0}; >=4200 => 100, below 3400 => 0. N

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Logitech G | Logitech G435 LIGHTSPEED headset (via 2.4 GHz dongle) | 046D:0ADF | headset |

## machenike.cpp

### Machenike L7 feature report 0x51 command 06 status read (Machenike) - hid_feature

Request: SetFeature, 21 bytes: 51 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 (report ID 51, command 06, rest zero).  
Reply: GetFeature(0x51), must be exactly 21 bytes: r[0]==51, r[1]==06, r[4..7]==8A 24 4E FF, (r[10]&7)==(cable?0:1). connected = cable \|\| (r[10]&8); if connected: percent=r[11] (must be <=100, 0 valid), charging = (r[12]==1) (r[12]>1 rejected); disconnected => percent -1. Captured receiver: 51 06 01 00 8A 24 4E FF 05 01 09 40 00 ... (64%); cable charging: ...05 01 00 4A 01 ... (74%); receiver cached/di

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Machenike | Machenike L7 Arctic / L7 Mix (2.4 GHz receiver; HID product string must be 'L7 Mix') | 248A:FF4C | mouse |
| Machenike | Machenike L7 Arctic / L7 Mix (USB cable) | 248A:FF4E | mouse |

## maono.cpp

### MAONO PD200W register GET (report C4, checksum two's-complement)  (MAONO) - hid_output+input

Request: Write 64 bytes, report ID C4 included, zero padded: C4 09 00 00 04 42 00 ED FE 00 ... ; [1]=length 9, [4]=04 (GET), [5..6]=register 0x0042 LE, [7..8]=checksum LE where Checksum = (0x10000 - (sum of bytes[0..6] & 0xFFFF)) & 0xFFFF (=0xFEED).  
Reply: Report with reply[0]==C4, length=reply[1] (11..reply.size()), reply[2]==0, reply[3]==0, reply[4]==04; bodyEnd=length-2, (bodyEnd-5)%4==0; LE16 at bodyEnd must equal Checksum(reply,bodyEnd) (same two's-complement formula over bytes [0..bodyEnd-1]); body = repeated 4-byte (register LE16, value LE16) from offset 5; register 0x0042 value = percent (>100 => reject). Charging and link state not implemen

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MAONO | MAONO PD200W microphone (2.4 GHz receiver) | 352F:040E | other |

## mchose.cpp

### MCHOSE M HUB feature report 0x12, inverted-bytes status (cmd 06) (MCHOSE) - hid_feature

Request: SetFeature, featLen bytes (65), all bytes 0xFF (inverted zero padding) except [0]=12 and [1]=F9 (0x06 ^ 0xFF): 12 F9 FF FF ... Must be re-sent for every read attempt (reading again without asking returns the request itself).  
Reply: GetFeature(0x12): size>=13, r[0]==12, r[1]==F9. Payload p[i]=r[2+i]^0xFF for i in 0..10. All-zero payload => mouse asleep (state 0, still echoes). Else field=p[0]\|p[1]<<8 must equal vid (5253) / on 3837: 41E4 (100C) or 3837 (others); level=p[9] (r[11]^FF) must be <=100; charging=p[10]; flags=p[8] (09 receiver, 00 cable). via = (flags==0 && charging) ? USB cable : 2.4 GHz receiver. p[2..3]=model, 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE L7 / L7 Pro / L7 Ultra, M7 / M7 Ultra, A7 / A7 Ultra, K7 (receiver PID 1020 shared; name from product string) | 5253:any | mouse |
| MCHOSE | MCHOSE A5 V2 Ultra receiver (verified; vid field 41E4) | 3837:100C | mouse |
| MCHOSE | MCHOSE A7 V2 Ultra+ receiver (issue 227) | 3837:100B | mouse |
| MCHOSE | MCHOSE MCHOSE receiver | 3837:100A | mouse |
| MCHOSE | MCHOSE K7 Ultra receiver (vid field 3837) | 3837:1001 | mouse |
| MCHOSE | MCHOSE MCHOSE receiver | 3837:1012 | mouse |

## mchose_a5.cpp

### MCHOSE A5 gen-1 (VID 2023) feature report cmd 0x83 (page 0) (MCHOSE) - hid_feature

Request: SetFeature, featLen() bytes (65): 00 00 00 02 02 00 83 then zeros (req[0]=report id 00, req[3]=02 route mouse, req[4]=02 payload length, req[5]=00 page, req[6]=83 battery cmd).  
Reply: GetFeature(report 0): size>=9; accepted if r[0]==A1 or r[1]==A1 (at = r[1]==A1 ? 1 : 0); r[at+4]==00 (page) and r[at+5]==83; level=r[at+7] (0xFF rejected, clamp to 100), charging = r[at+6]!=0. (A1 = OK, A3 = unsupported per reference.) If collection works but mouse silent: asleep=true, shown only for receivers that have answered before (static set 'answered'); cable models not shown when silent.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE A5 Pro / Pro Max (1K 2.4 GHz receiver) | 2023:F013 | mouse |
| MCHOSE | MCHOSE A5 Pro / Pro Max (4K 2.4 GHz receiver) | 2023:F015 | mouse |
| MCHOSE | MCHOSE A5 Pro (USB cable) | 2023:F017 | mouse |
| MCHOSE | MCHOSE A5 Pro Max (1K receiver) | 2023:F018 | mouse |
| MCHOSE | MCHOSE A5 Pro Max (USB cable) | 2023:F019 | mouse |

## mchose_g3.cpp

### MCHOSE G3 V2 output report 55 30 A5 ... / reply AA 30 (MCHOSE) - hid_output+input

Request: Write: 00 55 30 A5 0B 2E 01 01 01 00 00 (report ID 0 + payload 55 30 A5 0B 2E 01 01 01 00 00, zero padded to 64).  
Reply: Input report (leading 0 stripped), n>=10, r[0]==AA && r[1]==30; percent=r[8] (must be 1..100 else fail); charging = r[9]==1. Name = HID product else 'MCHOSE G3 V2'; key mchose:g3v2; graceSec 1800.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE G3 V2 (2.4 GHz receiver) | 3837:4245 | mouse |
| MCHOSE | MCHOSE G3 V2 (USB cable) | 3837:418C | mouse |

## mchose_headset.cpp

### MCHOSE 'MC' headset protocol (report 0x55, AA 01 frame, sub-command 0x0B) (MCHOSE) - hid_output+input

Request: Write: 55 AA 01 00 01 00 01 0B 00 (report ID 55; start AA, version 01, flags 00, length 01, type 00 01, sub-command 0B read battery, checksum 00).  
Reply: r[0]==55; frame f=r+1: f[0]==AA, f[1]==01, f[4]==00; reply if f[5]==01 && f[6]==0B, or notify if f[5]==04 && f[6]==22; len=f[3] (>=3 and 6+len<size-1); checksum byte f[6+len] must equal (flags==1 ? f[2]^f[3]^f[4]^f[5]^XOR(f[6..6+len-1]) : 0); body=f+7: body[0]==0 => headset off/asleep (asleep=true, keep last value); else percent = body[1]&0x7F (<=100), charging = body[1]&0x80.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE V9 Pro 2 (2.4 GHz dongle) | 3837:6011 | headset |

## mchose_keyboard.cpp

### MCHOSE GLW keyboard func-config read (cmd 05) (MCHOSE) - hid_output+input

Request: Write: 00 55 05 00 38 38 00 00 00 (report ID 00; flag 55, command 05, 00, checksum 0x38 (56), size 0x38 (56), offset lo 00, offset hi 00, 00; checksum = (size + offset + payload) & 0xFF, no payload on reads). Read func-config, 56 bytes at offset 0.  
Reply: Input: r[0]==AA, r[1]==05, r[5]==0 && r[6]==0, size=r[4] (>=33, 8+size<=len); checksum: (r[4]+r[5]+r[6]+r[7]+sum(r[8..8+size-1])) & 0xFF == r[3]; payload from byte 8; battery byte = r[8+32]: percent = &0x7F (<=100), charging = bit 7. Name from HID product minus ' 2.4G' suffix else 'MCHOSE keyboard'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE G75 V2 / G87 V2 / K99 V3 on shared 2.4G receiver (K87S uses QHW protocol and never answers) | 3837:3033 | keyboard |

## mchose_modern.cpp

### MCHOSE M HUB 'modern' report 0x4D device info (cmd 0x0900) (MCHOSE) - hid_output+input

Request: Write outLen() bytes (64), report ID 4D included: 4D 01 01 00 00 09 00 00 08 00 ... ; [0]=4D, [1]=01, [2]=01 read flag, [3]=00 len, [4..5]=command 0x0900 LE (00 09), [6]=biz 00, [7]=seq 00, [8]=XOR of bytes 2..7 (=0x08). Asserted by tests/mchose_modern_driver_test.cpp:78.  
Reply: r[0]==4D, size>=10, LE16 r[4..5]==0x0900; len=r[3] (8+len < size). len<14 => 'not linked' (mouse off; e.g. 4D 01 01 01 00 09 00 00 FF 00 ...). Else checksum r[8+len] == XOR(r[2..7+len]); data at r[8..]: data[0..1]==3837 LE, data[10] link status (0 not linked => asleep, 1 USB cable, 2 receiver), data[11] charging (==1), data[12] percent (<=100, else reject), data[13] game mode. Name = HID product e

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MCHOSE | MCHOSE K7 V2 Ultra+ (receiver, tested) | 3837:1014 | mouse |
| MCHOSE | MCHOSE new-family mouse receiver (untested) | 3837:1018 | mouse |
| MCHOSE | MCHOSE new-family mouse receiver (untested) | 3837:1016 | mouse |
| MCHOSE | MCHOSE new-family mouse receiver (untested) | 3837:102C | mouse |
| MCHOSE | MCHOSE new-family mouse receiver (untested) | 3837:102D | mouse |
| MCHOSE | MCHOSE K7 V2 Ultra+ (USB cable, tested) | 3837:4028 | mouse |

## misc_mice.cpp

### Motospeed X6 output B5 06 / reply B4 (Motospeed) - hid_output+input

Request: Write: B5 06 (report ID B5, 06, zero padded). Cable PID FFF1: nothing sent, entry added with charging=true.  
Reply: First input report with size>20 and r[0]==B4; raw=r[20]; charging = raw>=128; percent = Clamp100(charging ? raw-128 : raw).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Motospeed | Motospeed X6 (receiver) | 0BDA:FFE0 | mouse |
| Motospeed | Motospeed X6 (receiver) | 0BDA:FFF2 | mouse |
| Motospeed | Motospeed X6 (USB cable; reported as charging, no battery level) | 0BDA:FFF1 | mouse |

### Xenta receiver passive input report 03 (Delux M900 / Attack Shark / Inphic / ARDOR Fury V2) (Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed)) - hid_input_passive

Request: none (passive; nothing is sent to the receiver).  
Reply: Input report 03 every ~2 s: [03][model][event 40 or 41][state][level] (xenta_protocol.cpp ParseBatteryReport: size>=5, r[0]==03, r[2] in {40,41}). Model name by r[1] table (0x73 IN10R MAX, 0x74 IN10 MAX, 0x3D/0x30/0x50 Delux M900 Pro, 0x55 AS X11, 0x4E AS X3 Max, 0xE5 AS V3 Pro, 0x24 AS V6, 0x10 AS X6/R1 tens); else 'Wireless mouse'. A reading counts only when two consecutive frames agree (prev==l

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | Xenta-family receiver (2.4 GHz receiver) | 1D57:FA60 | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | Xenta-family receiver (2.4 GHz receiver) | 1D57:FA65 | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | Xenta-family receiver (USB cable) | 1D57:FA55 | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | Xenta-family receiver (USB cable) | 1D57:2155 | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x73 in frame byte 1: Inphic IN10R MAX | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x74 in frame byte 1: Inphic IN10 MAX (official table, untested) | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x3D in frame byte 1: Delux M900 Pro | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x30 in frame byte 1: Delux M900 Pro | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x50 in frame byte 1: Delux M900 Pro | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x55 in frame byte 1: Attack Shark X11 | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x4E in frame byte 1: Attack Shark X3 Max | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0xE5 in frame byte 1: Attack Shark V3 Pro | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x24 in frame byte 1: Attack Shark V6 | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | model code 0x10 in frame byte 1: Attack Shark X6 / R1 (level in tens) | 1D57:any | mouse |
| Delux, Attack Shark, Inphic, ARDOR GAMING, Moxanic (unconfirmed) | ARDOR GAMING Fury V2 (frame 03 00 40 ...) | 1D57:FA60 | mouse |

### Ajazz AJ179 family device-info command 0x10 (32-byte report) (Ajazz) - hid_output+input

Request: Write: 00 10 (report ID 00, command 10, zero payload so checksum 0), zero padded to 32 payload bytes.  
Reply: r.size()>=32, r[0]==10, r[1]==00 (ok), checksum (BYTE)sum(r[4..30]) == r[31]. r[4..7] ASCII model id (e.g. 'M179' => 'Ajazz AJ179'), r[12] charging (!=0), r[13] percent (>100 rejected), r[14] mouse connected (receiver only; cable always connected). If not connected percent unset.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Ajazz | Ajazz AJ179 family receiver (name AJ<digits> from reply model id 'Mxxx', else 'Ajazz mouse') | 249A:any | mouse |
| Ajazz | Ajazz AJ179 family on USB cable (VID 248A, any unclaimed PID with matching collection) | 248A:any | mouse |

### AJAZZ AJ-series (SONiX VID 3151) feature F7 poll / report 05 read (AJAZZ) - hid_feature

Request: SetFeature, featLen (65) bytes: 00 F7 00 ... (report ID 0, opcode F7 status poll, zero payload).  
Reply: Sleep(30) then GetFeature(0x05): size>=4, r[0]==05, r[1]==0, r[2]==0 (else reconnect garbage); percent=r[3] (>100 rejected); connected = pct>0 (0 = link up but mouse off).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AJAZZ | AJAZZ AJ159 PRO / APEX and siblings (any unclaimed 3151 PID with FFFF:02 collection; name from HID product string) | 3151:any | mouse |

### AJAZZ AJ139 V2 MC / PID 2255 output 55 30 A5 / reply AA 30 (AJAZZ) - hid_output+input

Request: Two variants tried in order, report ID 00: (1) 00 55 30 A5 2E 2E (werquess: byte3 = low byte of sum of bytes 4..63) ; (2) if no reply: 00 55 30 A5 0B 2E 01 01 (nico2525nn).  
Reply: Input with size>9, r[0]==AA, r[1]==30 (other AA FA / AA ED reports skipped); percent=r[8] (>100 rejected), charging = r[9]!=0 (non-zero on USB power); connected = cable \|\| r[8]>0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AJAZZ | AJAZZ AJ139 V2 MC and siblings (K-snake X11, NJ07/NJ08 V2 share PID) - 2.4 GHz dongle | A8A5:2255 | mouse |
| AJAZZ | same mice on USB cable | A8A4:2255 | mouse |

### Incott G23 V2 / G24 PixArt feature report 09 cmd 89 (Incott) - hid_feature

Request: SetFeature: 09 89 (report ID 09, command 89; padded to 8-byte feature report).  
Reply: Poll GetFeature(0x09) up to 10 times with Sleep(50) before each: size>=4, r[0]==09, r[1]==89, (r[2]\|r[3])!=0 (stale otherwise). percent = r[2]&0x7F (>100 rejected), charging = r[2]&0x80, r[3] dpi/rate. connected = cable \|\| pct>0 (0 from dongle = off). graceSec 1800 on receiver. Name 'Incott mouse'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Incott | Incott G23 V2 / G24 (2.4 GHz dongle) | 093A:522C | mouse |
| Incott | Incott G23 V2 / G24 (USB cable) | 093A:622C | mouse |

### Wraith W1 (PixArt FF05) device-info 8F + per-button 86 sweep + status input report 09 (Wraith) - hid_feature (requests) + hid_input_passive (status push on report 09)

Request: SetFeature (8-byte feature, report ID 09): 09 8F (read device info), then GET 09 until echo; sweep of 09 86 <button> for buttons 0,1,2,4,3 (read-only per-button reads); then keep-alive beats of 09 86 00 up to 4 times.  
Reply: Model check: GetFeature(09) with r[0]==09, r[1]==8F, model=r[3]: 18 = W1 Standard, 20 = W1 Freestyle; other code => not W1 (left to Incott, model cleared). Battery arrives as pushed input report 09: [09][battery][rate\|slot<<4]; accepted if r[0]==09 && (r[1]&0x7F)<=100; percent = r[1]&0x7F, charging = r[1]&0x80; connected = cable \|\| pct>0 \|\| charging. Once seen as W1 (static knownModel) stays 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Wraith | Wraith W1 / W1 Freestyle (2.4 GHz dongle) | 093A:522C | mouse |
| Wraith | Wraith W1 / W1 Freestyle (USB cable) | 093A:622C | mouse |

### Delux M800 Pro feature report 0x0C status query (Delux) - hid_feature

Request: SetFeature, featLen (33) bytes: 0C 01 20 00 <seq> 00 ... ; seq = ++static s_deluxSeq (incrementing, dongle requires it).  
Reply: Sleep(20) then GetFeature(0x0C): size>=20, r[0]==0C, r[2]==20. [8..11] ASCII model ('M802'), [15] sensor, [6] link (receiver: if 0 re-query once with a new seq and use second reply), [18] percent (>100 rejected), [19] state: 0 discharging, 1 charging, 2 full. connected = r[6]!=0 \|\| pct>0. state 2 => percent 100, charging; state 1 => charging, percent only if connected && pct>0; else percent if c

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Delux | Delux M800 Pro (2.4 GHz receiver) | 248A:5B2F | mouse |
| Delux | Delux M800 Pro (USB cable) | 248A:5B2E | mouse |

## moondrop.cpp

### MOONDROP GM01 Pro WalkPlay control channel (report 4B, read 0x27 / 0x31) (MOONDROP, WalkPlay) - hid_output+input

Request: Write: 4B 80 27 00 (battery read) and 4B 80 31 00 (link read): [4B][dir 80 = read][cmd][len 00]. Write dir would be 01 but only reads are sent.  
Reply: Reply [4B][80][cmd][len]...: battery: r[3]>=6, r[8] link !=0 (01 while headset on and paired), r[9] percent (<=100) -> via 2.4 GHz receiver. Link query 31: r[3]>=1 && r[4]==0 => dongle unlinked (headset off / on cable) -> connected=false. No answer: if cable (single collection, no &col) -> USB cable, charging=true, last level kept; else claim silently (graceSec 1800).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MOONDROP, WalkPlay | MOONDROP GM01 Pro (2.4 GHz dongle or USB cable) | 35D8:0133 | headset |

## msi.cpp

### MSI Center query: output 0F 20, reply byte 14 (bit 7 charging) (MSI) - hid_output+input

Request: Write: 00 0F 20 (report ID 0, 0F 20, zero padded to 64). The 41 80 'remote control' command MSI Center also sends is deliberately NOT sent.  
Reply: Input n>=15, r[0]==0F, r[1]==20; r[14]: bit 7 charging, bits 0-6 percent (>100 rejected). percent 0 and not charging => asleep=true (last value kept). Example pushed frame 0F 20 00 00 23 05 7A 91 00 00 00 00 05 80 56 xx -> 0x56 = 86%. graceSec 1800.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MSI | MSI VERSA 300 ELITE WIRELESS | 0DB0:9E22 | mouse |
| MSI | MSI Clutch GM31 Lightweight Wireless (receiver) | 0DB0:0D3C | mouse |
| MSI | MSI Clutch GM31 Lightweight Wireless (USB cable) | 0DB0:0D3B | mouse |

### MSI Clutch GM41 passive A0 <raw> 07 frames (approximate) (MSI) - hid_input_passive

Request: none (no query exists; dongle pushes frames only while the mouse moves).  
Reply: Input n>=7, r[0]==A0, r[2]==07; raw=r[1], flags=r[3]; percent = Clamp100((raw*51 + 1760 + 50)/100) (linear fit through raw 0x4D=57%, 0x48=54%, 0x45=53%); status.detail = 'approximate (raw 0xNN, flags 0xNN)'; percent 0 w/o charging => asleep. Frame shape A0 <raw> 07 <flags> 94 00 94.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| MSI | MSI Clutch GM41 Lightweight Wireless (receiver; untested) | 0DB0:0D4C | mouse |
| MSI | MSI Clutch GM41 Lightweight Wireless (USB cable; untested) | 0DB0:0D4B | mouse |

## niceboy.cpp

### Niceboy MW400 report 05 24 FA 48 (millivolts) (Niceboy) - hid_output+input

Request: Write: 05 24 FA 48 (report ID 05, then 24 FA 48, zero padded to 32). The vendor app sends it about every 27 s.  
Reply: Input report with size>=7, r[0]==05, r[2]==FA, r[3]==48 (r[1] varies). raw = r[4] \| r[5]<<8; millivolts = raw*990/240; charging = r[6]!=0; r[4]\|r[5]\|r[6]==0 => mouse not linked/asleep (asleep=true, last value kept). Percent table in 10% steps: >=4200 mV 100, >=4100 90, >=4000 80, >=3900 70, >=3800 60, >=3700 50, >=3500 40, >=3400 30, >=3200 20, else 10. Captured: 05 49 FA 48 EA 03 00 00 01 FB 0

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Niceboy | Niceboy MW400 (2.4 GHz Wireless Receiver) | 248A:FA02 | mouse |

## ninjutso.cpp

### Ninjutso Sora V2 feature report 05 command 15 (Ninjutso) - hid_feature

Request: SetFeature, 32 bytes: 05 15 00 00 01 00 ... (req[0]=05 report ID, req[1]=15 command, req[4]=01).  
Reply: GetFeature(0x05): size>=13, r[0]==05, r[1]==15, r[9]<=100 (indices include report ID). battery r[9] (0 means 100%, applied on cable too), charging r[10]!=0, online r[12]; connected = cable \|\| r[12]!=0 (cable answers r[12]=0). Disconnected receiver => percent -1. Captured cable reply: 05 15 00 00 01 00 00 00 00 4C 01 00 00 ...

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Ninjutso | Ninjutso Sora V2 (1K 2.4 GHz receiver) | 1915:AE1C | mouse |
| Ninjutso | Ninjutso Sora V2 (USB cable) | 1915:AE11 | mouse |

### Ninjutso Ten / Ten Air feature report 06 commands 13/12/11 (Ninjutso) - hid_feature

Request: Three sequential SetFeature, 16 bytes each: 06 13 00 00 01 00 ... (online), 06 12 00 00 01 00 ... (battery %), 06 11 00 00 01 00 ... (charging) (q[0]=06, q[1]=cmd, q[4]=01).  
Reply: GetFeature(0x06) after each, size==16, r[0]==06, r[1]==cmd; value=r[8]. online must be 1; percent <=100; charging != 0. Entry skipped if any query fails or online != 1. Name from HID product else 'Ninjutso Ten / Ten Air'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Ninjutso | Ninjutso Ten / Ten Air (receiver) | 093A:EB01 | mouse |
| Ninjutso | Ninjutso Ten / Ten Air (USB cable) | 093A:E020 | mouse |

## nothing_ear.cpp

### Nothing / CMF Ear NT Link RFCOMM (0xC007 battery) (Nothing, CMF by Nothing) - bt_rfcomm

Request: send() of 10-byte frame 55 60 01 07 C0 00 00 01 [crc lo][crc hi] (cmd 0xC007 LE = 07 C0, payload len 0, seq=1). crc = CRC-16/MODBUS (init 0xFFFF, per byte crc^=b; 8x: if crc&1 crc=(crc>>1)^0xA001 else crc>>=1) over bytes 0..7, stored little endian  
Reply: Scan recv stream for 55 60 01; plen=byte[5]; total=8+plen+2; verify CRC-16/MODBUS over first 8+plen bytes == LE bytes at 8+plen; cmd = byte3\|byte4<<8 must be 0xC007 or push 0xE001. Payload p=data+8: p[0]=count N, require 1+2N<=plen; N pairs (id,status): id 02 left, 03 right, 04 case; status bit7 charging, bits0..6 percent (>100 skipped). Device percent = min(left,right) if both known else whichev

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Nothing, CMF by Nothing | Nothing Ear (3a)/(a)/(2)/Ear/CMF Buds etc.; matched by Bluetooth friendly name (contains 'nothing'+'ear'/'buds', or 'ear (', 'ear 3a', 'cmf buds'), no VID/PID | N/A:N/A | headset |

## nuphy.cpp

### NuPhy WH80 USB (NuPhyIO GetFunc 05 offset 0020) (NuPhy) - hid_output+input

Request: Write (output report) 9 bytes zero-padded: 00 55 05 00 21 01 20 00 00 (leading 00 = report ID; payload 55 05 00 21 01 20 00 00). Flush() before; write timeout 400 ms  
Reply: Read until 64-byte reply with r[0]=AA r[1]=05 r[2]=00 r[4]=01 r[5]=20 r[6]=00 r[7]=00; checksum r[3] == (sum of bytes r[4..63]) & 0xFF; value r[8]: percent = r[8]&0x7F (must be <=100), charging = r[8]&0x80. Example reply AA 05 00 05 01 20 00 00 E4 00... (docs/nuphy.md) = 100% charging. WH80 steps of 10%

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| NuPhy | NuPhy WH80 (USB cable; Bluetooth/receiver untested) | 19F5:A011 | keyboard |

## nzxt.cpp

### NZXT Lift Elite Wireless (CAM telemetry 4E 02 81 .. B0) (NZXT) - hid_output+input

Request: Write 65 bytes: 00 4E 02 81 00 B0 00 ... (report ID 0, then 64-byte packet 4E 02 81 00 B0 00..; 02=mouse, 81=read property, B0=telemetry). Flush before  
Reply: Read up to 10 times (150 ms each); require n>=27, r[0]=0x4E; skip r[1]==0xE5 (dongle ack); need r[1]==0x02 and r[2]==0x97. percent = r[17] \| r[18]<<8 (>100 => fail); mV = r[8]<<8\|r[9] (big endian; accepted only 3000..4500); charging = r[22]&1. If none read: asleep=true

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| NZXT | NZXT Lift Elite Wireless (2.4 GHz dongle) | 1E71:2101 | mouse |
| NZXT | NZXT Lift Elite Wireless (USB cable) | 1E71:2129 | mouse |

## phonelink.cpp

### Microsoft Phone Link StartMenuCompanion.json (Microsoft Phone Link (any linked phone)) - external_tool

Request: none (passive file read with share read/write/delete)  
Reply: JSON field "speak" must end with ' - Connected to your PC'; name = text before suffix. Battery: first 'Battery <1-3 digits>% remaining' in the file; charging if followed by ', charging'; percent 0..100 else no device. Stale if file mtime older than 3 h (kStaleSec=10800) => asleep=true (dimmed). Kind Phone, via 'Phone Link', key 'phonelink'

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Microsoft Phone Link (any linked phone) | Any Android phone linked with Phone Link (name from JSON) | N/A:N/A | other |

## plantronics.cpp

### Poly/Plantronics BT600 dongle report 07 (HeadsetControl plantronics_bt600) (Plantronics, Poly) - hid_output+input

Request: Write sequence (Write API, default timeout 500 ms): (1) 06 01; (2) HELLO to adapter: 07 01 01 10 07 00 00 00 01 01 02 + zeros to 64 bytes; await reply op 08 grp 01 item 02 addr 00 (result ignored); (3) HELLO to headset: 07 01 01 10 07 20 00 00 01 01 02 ...; await op 08 grp01 item02 addr 02, failure   
Reply: IsReply: n>10, r[0]=07 r[1]=01 r[2]=01 r[3]=10 r[5]=reply addr (00 adapter / 02 headset) r[8]=op (08 hello ack, 03 get reply) r[9]=grp r[10]=item. Battery reply (op 03 grp 0A item 1A, size>=14): level=r[11], count=r[12]; require count>=2 and level<count; percent = level*100/(count-1); charging = r[13]!=0 (r[14],r[15] minutes hi/lo unused)

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Plantronics, Poly | Poly/Plantronics headset (e.g. Voyager 8200 UC) via BT600 | 047F:02EE | headset |
| Plantronics, Poly | Poly/Plantronics headset (e.g. Voyager 8200 UC) via BT600 | 047F:02F7 | headset |

## playstation.cpp

### DualShock 4 input-report battery (Sony) - hid_input_passive

Request: none (passive input). Bluetooth only (inLen>64): GetFeature(report 05) once, result ignored  
Reply: Read reports (>=10 bytes). Report 01 (USB; ignored when bt) byte 30, report 11 (BT) byte 32: lvl=b&0x0F, cable=b&0x10. If pid 0BA0 and b==0 => break (adapter without controller). percent = cable ? (lvl>=11 ? 100 : lvl*10) : lvl*10+5 (Clamp100); charging = cable && lvl<11. via: BT 'Bluetooth', 0BA0 'Wireless adapter', else 'USB cable'; key ps:<pid>:<FNV-1a hash of path>

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Sony | DualShock 4 v1 | 054C:05C4 | controller |
| Sony | DualShock 4 v2 | 054C:09CC | controller |
| Sony | DualShock 4 USB Wireless Adapter | 054C:0BA0 | controller |

### DualSense / DualSense Edge input-report battery (Sony) - hid_input_passive

Request: none (passive input). Bluetooth only (inLen>64): GetFeature(report 05) once, result ignored  
Reply: Report 01 (USB; ignored when bt) byte 53, report 31 (BT) byte 54: lvl=b&0x0F (0-10), state=b>>4. percent = Clamp100(lvl*10+5); charging = state==1; state==2 (full) => percent=100, charging=true

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Sony | DualSense | 054C:0CE6 | controller |
| Sony | DualSense Edge | 054C:0DF2 | controller |

## pulsar.cpp

### Pulsar Sonix 64-byte feature protocol (X2 V3 / eS), battery 08 81 01 (Pulsar) - hid_feature

Request: SetFeature 65 bytes: [00 report ID][p0=00][p1=08][p2=81][p3=01][0...] with p[62]=sum&0xFF, p[63]=sum>>8 where sum = 16-bit sum of packet bytes p[0..61] (=0x8A -> p62=8A p63=00). Then GetFeature(0) every 50 ms  
Reply: Reply w=r+1: w[1]==08, w[2]==81, w[3]==01 else keep polling. w[0]: 01 = answered, percent = w[6] (>100 e.g. FF => no reading); 02 pending; 05 pending/mouse off (sawOffline set from last answer). Offline = sawOffline at end. Cable products: charging=true always, percent set even 0; dongle: percent set only if >0, connected = battery && pct>0 (0% = off/out of range). Dongle name from HidProduct unle

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Pulsar | Pulsar X2 V3 (USB cable) | 3710:3402 | mouse |
| Pulsar | Pulsar X2 V3 eS (USB cable) | 3710:3406 | mouse |
| Pulsar | Pulsar 1K dongle (shared: X2 V3, Xlite V4, X3...) | 3710:5402 | mouse |
| Pulsar | Pulsar 8K dongle (X2 V3 eS, shared) | 3710:5403 | mouse |

## rapoo.cpp

### Rapoo Nordic 54L (VT_nrf54L) report 07 (Rapoo) - hid_input_passive

Request: none (passive; no command or handshake)  
Reply: Report ID 07 at data[0], size>=9. data[1]&0x0F = connection (0 receiver, 1 Bluetooth, 2 cable; >2 rejected). state=data[7], percent=data[8]. state must be 1 (discharging) or 2 (charging) (0 = invalid/transition); percent>100 rejected. charging = state==2. If size>=15 mousePid = data[13] \| data[14]<<8 (13-byte collection lacks it: falls back to receiver pid). Identity key rapoo:<cable pid of model

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Rapoo | Rapoo VT0 (USB cable) | 24AE:4610 | mouse |
| Rapoo | Rapoo VT0 (2.4 GHz receiver) | 24AE:1410 | mouse |
| Rapoo | Rapoo VT0 Max (USB cable) | 24AE:4620 | mouse |
| Rapoo | Rapoo VT0 Max (2.4 GHz receiver) | 24AE:1420 | mouse |
| Rapoo | Rapoo VT1 (USB cable) | 24AE:4615 | mouse |
| Rapoo | Rapoo VT1 (2.4 GHz receiver) | 24AE:1415 | mouse |
| Rapoo | Rapoo VT1 Max (USB cable) | 24AE:4644 | mouse |
| Rapoo | Rapoo VT1 Max (2.4 GHz receiver) | 24AE:1444 | mouse |
| Rapoo | Rapoo VT2 (USB cable) | 24AE:4622 | mouse |
| Rapoo | Rapoo VT2 (2.4 GHz receiver) | 24AE:1422 | mouse |
| Rapoo | Rapoo VT2 Max (USB cable) | 24AE:4623 | mouse |
| Rapoo | Rapoo VT2 Max (2.4 GHz receiver) | 24AE:1423 | mouse |
| Rapoo | Rapoo VT3 (USB cable) | 24AE:4612 | mouse |
| Rapoo | Rapoo VT3 (2.4 GHz receiver) | 24AE:1412 | mouse |
| Rapoo | Rapoo VT3 Max (Gen 2) (USB cable) | 24AE:4617 | mouse |
| Rapoo | Rapoo VT3 Max (Gen 2) (2.4 GHz receiver) | 24AE:1417 | mouse |
| Rapoo | Rapoo VT3 Max V2 (USB cable) | 24AE:4B06 | mouse |
| Rapoo | Rapoo VT3 Max V2 (2.4 GHz receiver) | 24AE:1B06 | mouse |
| Rapoo | Rapoo VT3S (USB cable) | 24AE:4611 | mouse |
| Rapoo | Rapoo VT3S (2.4 GHz receiver) | 24AE:1411 | mouse |
| Rapoo | Rapoo VT3S Max (USB cable) | 24AE:4621 | mouse |
| Rapoo | Rapoo VT3S Max (2.4 GHz receiver) | 24AE:1421 | mouse |
| Rapoo | Rapoo VT7 (USB cable) | 24AE:4613 | mouse |
| Rapoo | Rapoo VT7 (2.4 GHz receiver) | 24AE:1413 | mouse |
| Rapoo | Rapoo VT7 Max (USB cable) | 24AE:4616 | mouse |
| Rapoo | Rapoo VT7 Max (2.4 GHz receiver) | 24AE:1416 | mouse |
| Rapoo | Rapoo VT9 (Gen 2) (USB cable) | 24AE:4614 | mouse |
| Rapoo | Rapoo VT9 (Gen 2) (2.4 GHz receiver) | 24AE:1414 | mouse |
| Rapoo | Rapoo VT9 Max (USB cable) | 24AE:4618 | mouse |
| Rapoo | Rapoo VT9 Max (2.4 GHz receiver) | 24AE:1418 | mouse |

### Rapoo legacy BB B0 7-byte report (VT3 Pro / VT1 Pro Max / VT3 Pro Max) (Rapoo) - hid_input_passive

Request: none (passive; no command or handshake)  
Reply: Report 'BB B0 [mode] [DPI lo] [DPI hi] [state] [percent]': data[0]==0xBB, data[1]==0xB0, size>=7; state=data[5], percent=data[6]. state 1 discharging / 2 charging else rejected; percent>100 rejected except state==2 && percent==0x7F (percentage unknown, charging). Captures: receiver 'BB B0 71 84 03 01 64' every ~3.2 s (100%); cable 'BB B0 71 84 03 02 5F' (charging 95%). Connection Unknown: via 'USB

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Rapoo | Rapoo VT3 Pro (USB cable) | 24AE:4415 | mouse |
| Rapoo | Rapoo VT3 Pro (2.4 GHz receiver) | 24AE:1215 | mouse |
| Rapoo | Rapoo VT1 Pro Max (USB cable) | 24AE:4433 | mouse |
| Rapoo | Rapoo VT1 Pro Max (2.4 GHz receiver) | 24AE:1233 | mouse |
| Rapoo | Rapoo VT3 Pro Max (receiver; no confirmed cable PID, own key) | 24AE:1244 | mouse |

## rawm.cpp

### RAWM HUB Hub-Web-2.0 event stream (CMD_QUERY/PING over 64-byte FF00:0001) (RAWM, SADES) - hid_output+input

Request: Write (200 ms timeout) 65-byte reports, unnumbered (00 prefix). Packet(event[,ch]) = 00 [C0\|ch (only for ESB channel; mouse behind receiver = channel 0)] [80\|len(event)&0x3F] event... Events: QUERY = 01 <len=13> 03 00 00 <unix seconds 8 bytes LE> (kCmdQuery 01, kOsPc 03); PING = 0E 04 00 00. Seque  
Reply: Input reports (report ID stripped): byte0 top two bits: 0xC0\|n = ESB channel n (only n==0 accepted, then next byte parsed); 0x80\|size = event data (size=low 6 bits) appended to stream; others (0x40 flow control) ignored. Stream: sync FF FF FF FF then [cmd\|((len>>4)&0xF0)] [len&0xFF] body, len includes 2 header bytes, cmd = low nibble. CMD_QUERY_RESULT (02): body = JSON text (NUL terminated, mus

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| RAWM, SADES | RAWM receiver | 1915:232A | mouse |
| RAWM, SADES | RAWM receiver | 1915:232B | mouse |
| RAWM, SADES | RAWM receiver | 1915:2335 | mouse |
| RAWM, SADES | RAWM receiver | 1915:2336 | mouse |
| RAWM, SADES | RAWM receiver | 1915:233B | mouse |
| RAWM, SADES | RAWM receiver | 1915:233C | mouse |
| RAWM, SADES | RAWM receiver (Leviathan V4 HS Receiver, tested) | 1915:2346 | mouse |
| RAWM, SADES | RAWM receiver | 1915:2347 | mouse |
| RAWM, SADES | RAWM receiver | 1915:234B | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2328 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2329 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:232C | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:232D | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:232E | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:232F | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2330 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2331 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2332 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2333 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2334 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2337 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2338 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2339 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:233A | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:233E | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:233F | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2340 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2341 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2343 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2344 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2348 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2349 | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:234A | mouse |
| RAWM, SADES | RAWM/SADES mouse (USB cable; model from RAWM HUB table, e.g. Leviathan V4 = 234A) | 1915:2352 | mouse |

## razer.cpp

### Razer 90-byte feature report (class 07 id 80/84) (Razer) - hid_feature

Request: SetFeature 91 bytes (report ID 0 + 90): r[0] status=0, r[1]=transaction id, r[2..4]=0, r[5]=data size, r[6]=command class, r[7]=command id, r[8..87] args=0, r[88]=crc = XOR of r[2..87], r[89]=0. Battery: tid, class 07, id 80, size 02. Charging: class 07 id 84 size 02. tids: keyboards from table: 9F   
Reply: GetFeature(0) 91 bytes; accept only if a[1]==tid, a[2..4]==0, a[5]==size, a[6]==class, a[7]==id, a[88]==XOR(a[2..87]). a[0] status: 01 busy (wait without resending), 02 ok (args=a[8..87]), 04 timeout (retry; => Offline, may be wrong tid), 05/03 unsupported/failed (return Unsupported). percent = Clamp100((args[1]*100+127)/255); charging = (charge reply args[1]==1). Offline => connected=false. Name 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:010D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:010E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:010F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0111 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0113 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0118 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:011A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:011B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:011C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0201 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0202 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0203 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0204 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0205 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0207 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0208 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0209 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:020F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0210 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0211 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0214 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0216 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0217 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:021A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:021E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:021F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0220 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0221 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0224 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0225 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0226 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0227 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0228 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:022A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:022B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:022C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:022D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:022F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0232 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0233 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0234 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0235 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0237 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0239 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:023A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:023B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:023F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0240 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0241 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0243 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0244 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0245 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0246 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:024A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:024B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:024C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:024D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:024E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0252 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0253 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0255 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0256 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0257 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0258 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0259 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:025A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:025C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:025D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:025E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0266 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0268 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0269 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:026F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0270 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0271 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0276 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0279 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:027A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0282 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0287 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:028A | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:028B | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:028C | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:028D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:028F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0290 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0292 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0293 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0294 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0295 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0296 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0298 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:029D | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:029E | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:029F | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A0 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A1 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A2 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A3 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A5 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A6 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02A7 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02B0 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02B6 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02B8 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02B9 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02BA | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02C5 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02C6 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02C7 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02C9 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02CD | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02CF | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02D2 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02D4 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02D5 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02D7 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02E0 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02E1 | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:02EA | keyboard |
| Razer | Razer keyboard/keypad/laptop (OpenRazer razerkbd table) | 1532:0A24 | keyboard |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0013 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0015 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0016 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:001F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0020 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0024 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0025 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0029 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:002E | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:002F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0032 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0034 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0036 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0037 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0038 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0039 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:003E | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:003F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0040 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0041 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0042 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0043 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0044 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0045 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0046 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0048 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:004C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:004F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0050 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0053 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0054 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0059 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:005A | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:005B | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:005C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:005E | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:005F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0060 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0062 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0064 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0065 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0067 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:006A | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:006B | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:006C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:006E | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:006F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0070 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0071 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0072 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0073 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0077 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0078 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:007A | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:007B | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:007C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:007D | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0080 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0083 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0084 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0085 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0086 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0088 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:008A | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:008C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:008D | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:008F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0090 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0091 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0094 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0095 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0096 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0098 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:0099 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:009A | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:009C | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:009E | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:009F | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A1 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A3 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A5 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A6 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A7 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00A8 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00AA | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00AB | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00AF | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B0 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B2 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B3 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B4 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B6 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B7 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B8 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00B9 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00BE | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00BF | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C0 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C1 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C2 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C3 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C4 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C5 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C7 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00C8 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00CB | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00CC | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00CD | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D0 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D1 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D3 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D4 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D6 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00D7 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00DA | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00DB | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00DE | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00DF | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00E0 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00E5 | mouse |
| Razer | Razer mouse/receiver (OpenRazer razermouse table) | 1532:00E6 | mouse |

## razer_headset.cpp

### Razer BlackShark V3 / V3 Pro vendor protocol (report 02, class 21) (Razer) - hid_output+input

Request: Write 64-byte output report 02: [02][00][60][00 00][00][04][00 00][dir][class][sub=00][argc=00]... b[0]=02,b[2]=60,b[6]=04,b[9]=dir,b[10]=class, b[62] = XOR of bytes 0..61. Handshake before reads: dir 00 class 02, dir 00 class 2A, dir 80 class 2A (Packet(0x00,0x02), Packet(0x00,0x2A), Packet(0x80,0x  
Reply: Read (>=15 bytes) until r[0]==02 && r[2]==60 && r[10]==class. battery r[13] (0..100, >100 rejected); r[14] charging flag; cable charging = reply to class 2A r[13]==1. charging = r[14]!=0 \|\| cableCharging. Names: 0576/0577 V3 Pro, else V3; via cable for 0576/0579 else 2.4 GHz receiver; key blackshark:<pid>

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer BlackShark V3 Pro (USB cable) | 1532:0576 | headset |
| Razer | Razer BlackShark V3 Pro (2.4 GHz receiver) | 1532:0577 | headset |
| Razer | Razer BlackShark V3 (USB cable) | 1532:0579 | headset |
| Razer | Razer BlackShark V3 (2.4 GHz receiver) | 1532:057A | headset |

### Razer BlackShark V2 HyperSpeed (MediaTek vendor HID, GET 21/2A) (Razer) - hid_output+input

Request: Write 64 bytes: b[0]=02 (report ID), b[2]=seq, b[6]=04, b[9]=80, b[10]=cmd, others 0; seq = 0x60 \| (counter++ & 0x1F); b[62] = XOR of b[0..61]. cmd 21 = battery, cmd 2A = charging. Flush before each  
Reply: Read until r.size()>=64, r[0]==02, r[2]==seq, r[10]==cmd, r[12]>=1, XOR(r[1..61]) == r[62]; value = r[13]. level must be 0..100; charging = value of cmd 2A >0

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer BlackShark V2 HyperSpeed (2.4 GHz dongle; wired 056E variant not handled) | 1532:0565 | headset |

### Razer BlackShark V2 Pro (2020) feature report FF (Razer) - hid_feature

Request: SetFeature 9 bytes: FF 0A 00 FD 04 12 F1 02 05 (report ID FF)  
Reply: GetFeature(FF), size must be 64. fresh if starts with FF 0F 05 FE 12 04 1F 08 05; offline only on the last (5th) read if starts with FF 01 00 FE 12 04 1F 08 05 (stale). If fresh: millivolts = r[12]<<8\|r[13]; connected = mV!=0; charging = r[11]==0x09; percent = r[14] if not charging and <=100 (receiver jumps to 80% when charging starts). Offline: millivolts 0, connected=false

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer BlackShark V2 Pro (2020) 2.4 GHz receiver | 1532:0528 | headset |

### Razer BlackShark V2 Pro (2023) 'PA' envelope (Razer) - hid_output+input

Request: Write 64-byte report: 02 80 <totalLen> 00 00 'P'(50) 'A'(41) <innerLen> 00 <type> <cmd> <flag> ... Remote on/off = 02 80 07 00 00 50 41 0E 00 02 E1 <01\|00> (then Sleep 35 ms). Query = 02 80 08 00 00 50 41 08 00 03 <cmd> 00 (cmd 21 battery, cmd 2A charging; type 03). Per query: Flush, one extra sacr  
Reply: Read (>=16 bytes) until r[0]==02 && r[12]==cmd && r[13]==01 (ACK) && r[14]>=1 (len); value=r[15]. level 0..100 else skipped; charging = value of cmd 2A > 0 (0 = on battery)

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer BlackShark V2 Pro (2023) HyperSpeed dongle | 1532:0555 | headset |

### Razer Barracuda X (2022) Airoha-bridge protocol (YS-Tech 0550 / Macronix 0552) (Razer) - hid_output+input

Request: 0550: output report 64 B: 02 80 <len> <crc lo> <crc hi> <payload...>, crc = CRC-16/XMODEM (init 0, poly 0x1021, MSB first: crc^=b<<8, 8x: crc&0x8000 ? (crc<<1)^0x1021 : crc<<1) over whole 64-byte report with crc bytes zero, LE; after each write GetInputReport(02): [02]['O'] taken, 'F' busy (retry up  
Reply: Input 0550: [02][len][stream..]; 0552: [01][80][len][stream..]. Stream frames start 50 49, 10-byte header, payload length = bytes 8..9 LE (frame len = 10+that). GET reply match: f[2]==08, f[10]==cmd, f[11]==01; value f[13] if f[12]>=1. percent = battery (0..100); charging = cable value == 1

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer Barracuda X (2022) YS-Tech 2.4 GHz receiver | 1532:0550 | headset |
| Razer | Razer Barracuda X 2.4 receiver (Macronix bridge) | 1532:0552 | headset |

### Razer BlackShark V3 X feature report 07 (Razer) - hid_feature

Request: SetFeature 64 bytes: req[0]=07 (report ID), req[1]=status 0, req[2]=txid (starts 0x40, pre-incremented), req[6]=02 (argc), req[7]=07 (class), req[8]=cmd (80 battery, 84 charging), req[62] = XOR of req[3..60] (inclusive)  
Reply: GetFeature(07), size>=63; need r[2]==txid, r[7]==07, r[8]==cmd, r[6]>=2; r[1]: 02 success or 01 busy accepted, else failure (headset off); value r[10]. percent = value of cmd 80 (<=100); charging = value of cmd 84 == 1. via 2.4 GHz receiver for 057D, USB cable for 057C

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Razer | Razer BlackShark V3 X HyperSpeed dongle | 1532:057D | headset |
| Razer | Razer BlackShark V3 X (USB cable) | 1532:057C | headset |

## redragon_evision.cpp

### Evision battery request 1A 02 on FF1C:0092 (ATK-V75X style) (Redragon, Evision) - hid_output+input

Request: Write 32-byte output report: 04 <seq lo> <seq hi> 1A 02 00 ... (seq = (seq % 0xFFFF)+1, static counter). Flush before  
Reply: Read until n>=10, r[0]==04, r[1..2]==seq, r[3]==1A, r[5]==0, r[6]==0: format 04 sl sh 1A 02 00 00 00 [percent] [state]; percent=r[8] (>100 => fail), state=r[9] (>2 fail); charging = state 1 or 2 (0 on battery). 0x61 = 97% matched vendor app. No reply => asleep=true. With USB cable plugged receiver repeats last value state 0

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Redragon, Evision | Redragon wireless mouse (e.g. K1NG M999) on Evision 2.4G Wireless Receiver | 320F:226F | mouse |

## rog.cpp

### ROG keyboards 12 01 battery query (ASUS ROG) - hid_output+input

Request: Write [rid][12][01] (rid = model reportId, 0 = unnumbered => 00 12 01), default timeout 500 ms; Flush first  
Reply: Read (>=11 bytes); for unnumbered a 00 is inserted at front to restore report ID slot; need size>=12. r[1]==FF && r[2]==AA => device behind receiver did not answer (asleep). Else r[1]==12 && r[2]==01: percent=r[6] (Falchion variants r[11]; <=100), charging = r[9]==1. Receiver (Omni) entries: skipped unless it has answered once awake (issue #140)

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASUS ROG | ROG Azoth (rid=2, iface=2, col=L"col02, battery byte 6, scale x1; Omni receiver channel) | 0B05:1A85 | keyboard |
| ASUS ROG | ROG Azoth (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1A85 | keyboard |
| ASUS ROG | ROG Azoth (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1A83 | keyboard |
| ASUS ROG | ROG Azoth Extreme (rid=2, iface=2, col=L"col02, battery byte 6, scale x1; Omni receiver channel) | 0B05:1B42 | keyboard |
| ASUS ROG | ROG Azoth Extreme (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1B3F | keyboard |
| ASUS ROG | ROG Azoth Extreme SE (rid=2, iface=2, col=L"col02, battery byte 6, scale x1; Omni receiver channel) | 0B05:1CF1 | keyboard |
| ASUS ROG | ROG Azoth Extreme SE (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1CEF | keyboard |
| ASUS ROG | ROG Azoth X (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1C25 | keyboard |
| ASUS ROG | ROG Azoth X (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1C24 | keyboard |
| ASUS ROG | ROG Falchion (rid=0, iface=1, col=any, battery byte 11, scale x1; receiver/wired) | 0B05:193E | keyboard |
| ASUS ROG | ROG Falchion (rid=0, iface=1, col=any, battery byte 11, scale x1; receiver/wired) | 0B05:193C | keyboard |
| ASUS ROG | ROG Falchion RX (rid=0, iface=-1, col=any, battery byte 11, scale x1; receiver/wired) | 0B05:1B04 | keyboard |
| ASUS ROG | ROG Falchion RX Low Profile (rid=2, iface=2, col=L"col02, battery byte 11, scale x1; Omni receiver channel) | 0B05:1B06 | keyboard |
| ASUS ROG | ROG Strix Scope II 96 (rid=2, iface=2, col=L"col02, battery byte 6, scale x1; Omni receiver channel) | 0B05:1AB0 | keyboard |
| ASUS ROG | ROG Strix Scope II 96 (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1AAE | keyboard |
| ASUS ROG | ROG Strix Scope II 96 RX (rid=2, iface=2, col=L"col02, battery byte 6, scale x1; Omni receiver channel) | 0B05:1B7A | keyboard |
| ASUS ROG | ROG Strix Scope II 96 RX (rid=0, iface=1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1B78 | keyboard |
| ASUS ROG | ROG Strix Scope RX TKL (rid=0, iface=-1, col=any, battery byte 6, scale x1; receiver/wired) | 0B05:1A07 | keyboard |

### ROG mice 12 07 battery query (ASUS ROG) - hid_output+input

Request: Write [rid][12][07] (rid 0 => 00 12 07; Omni channel rid 03), default timeout 500 ms; Flush first  
Reply: Same envelope as keyboards: FF AA at r[1..2] = asleep. Mouse: level = r[5] (r[7] for ROG Strix Carry) * scale (x25 for older 0-4 gauges: Chakram, Gladius II, Keris, Pugio II, Strix Impact II, Strix Carry; x1 otherwise); valid if 1..100 else asleep (0 = unavailable); charging = r[10]!=0

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASUS ROG | ROG Chakram (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:18E5 | mouse |
| ASUS ROG | ROG Chakram (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:18E3 | mouse |
| ASUS ROG | ROG Chakram X (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A1A | mouse |
| ASUS ROG | ROG Chakram X (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A18 | mouse |
| ASUS ROG | ROG Gladius II Wireless (rid=0, iface=2, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:18A0 | mouse |
| ASUS ROG | ROG Gladius III Wireless (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:197F | mouse |
| ASUS ROG | ROG Gladius III Wireless (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:197D | mouse |
| ASUS ROG | ROG Gladius III Aimpoint (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1A72 | mouse |
| ASUS ROG | ROG Gladius III Aimpoint (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A72 | mouse |
| ASUS ROG | ROG Gladius III Aimpoint (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A70 | mouse |
| ASUS ROG | ROG Gladius III Aimpoint EVA-02 (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1B0C | mouse |
| ASUS ROG | ROG Gladius III Aimpoint EVA-02 (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1B0A | mouse |
| ASUS ROG | ROG Harpe Ace Aim Lab Edition (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1A94 | mouse |
| ASUS ROG | ROG Harpe Ace Aim Lab Edition (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A94 | mouse |
| ASUS ROG | ROG Harpe Ace Aim Lab Edition (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A92 | mouse |
| ASUS ROG | ROG Harpe Ace Extreme (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1B68 | mouse |
| ASUS ROG | ROG Harpe Ace Extreme (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1B69 | mouse |
| ASUS ROG | ROG Harpe Ace Extreme (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1B67 | mouse |
| ASUS ROG | ROG Harpe Ace Mini (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1B65 | mouse |
| ASUS ROG | ROG Harpe Ace Mini (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1B63 | mouse |
| ASUS ROG | ROG Harpe II Ace (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1AD0 | mouse |
| ASUS ROG | ROG Harpe II Ace (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1C69 | mouse |
| ASUS ROG | ROG Keris Wireless (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1960 | mouse |
| ASUS ROG | ROG Keris Wireless (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:195E | mouse |
| ASUS ROG | ROG Keris Wireless EVA Edition (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1A59 | mouse |
| ASUS ROG | ROG Keris Wireless EVA Edition (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1A57 | mouse |
| ASUS ROG | ROG Keris Wireless Aimpoint (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1A68 | mouse |
| ASUS ROG | ROG Keris Wireless Aimpoint (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1A6A | mouse |
| ASUS ROG | ROG Keris Wireless Aimpoint (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A68 | mouse |
| ASUS ROG | ROG Keris Wireless Aimpoint (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1A66 | mouse |
| ASUS ROG | ROG Keris II Ace (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1B1A | mouse |
| ASUS ROG | ROG Keris II Ace (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1B18 | mouse |
| ASUS ROG | ROG Keris II Ace (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1B16 | mouse |
| ASUS ROG | ROG Keris II Origin (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1C0E | mouse |
| ASUS ROG | ROG Keris II Origin (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1C0C | mouse |
| ASUS ROG | ROG Keris II Origin KJP (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1D4E | mouse |
| ASUS ROG | ROG Keris II Origin KJP (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1D4C | mouse |
| ASUS ROG | ROG Pugio II (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1908 | mouse |
| ASUS ROG | ROG Pugio II (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1906 | mouse |
| ASUS ROG | ROG Spatha X (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1979 | mouse |
| ASUS ROG | ROG Spatha X (rid=0, iface=0, col=any, battery byte 5, scale x1; receiver/wired) | 0B05:1977 | mouse |
| ASUS ROG | ROG Strix Carry (rid=0, iface=1, col=any, battery byte 7, scale x25; receiver/wired) | 0B05:18B4 | mouse |
| ASUS ROG | ROG Strix Impact II Wireless (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1949 | mouse |
| ASUS ROG | ROG Strix Impact II Wireless (rid=0, iface=0, col=any, battery byte 5, scale x25; receiver/wired) | 0B05:1947 | mouse |
| ASUS ROG | ROG Strix Impact III Wireless (rid=3, iface=2, col=L"col03, battery byte 5, scale x1; Omni receiver channel) | 0B05:1AD7 | mouse |

### ROG Omni Receiver (1ACE) device list A0 + per-channel read (ASUS ROG) - hid_output+input

Request: Write [01][A0][00] on col01 (report ID 01); then per paired model the 12 01 / 12 07 query with report ID 02 (kb) or 03 (mouse) on its col  
Reply: List reply requires Reply::Ok (r[1]==A0,r[2]==00, size>=12); product ids in 4-byte slots from byte 5: pid = r[at] \| r[at+1]<<8, stop at pid 0 or end; each matched against models with reportId!=0

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASUS ROG | ROG Omni Receiver (paired devices resolved from model table channel entries) | 0B05:1ACE | other |

### ROG Pelta / Delta II headset CC 12 07/08 (ASUS ROG) - hid_output+input

Request: SetOutputAndRead (HidD_SetOutputReport + read) of CC 12 07 (battery), timeout 1200 ms; if it fails, Write CC 12 07 and Read; then CC 12 08 (charging)  
Reply: Need n>=8. r[0]==CC && r[1]==FF && r[2]==AA => asleep; r[0]==CC && r[1]==12: r[5]==FF && r[6]==AA => asleep; r[2]==cmd => ok. Battery (07): reply CC 12 07 00 00 [5] sleep minutes [6] battery % (FE = unknown => asleep) [7] low-battery alert %; percent = r[6] if <=100. Charging (08): CC 12 08 00 00 [5]: 1 = charging

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASUS ROG | ROG Pelta | 0B05:1B84 | headset |
| ASUS ROG | ROG Delta II | 0B05:1AFA | headset |

### ROG Cetra Open Wireless earbuds CC 12 12 (ASUS ROG) - hid_output+input

Request: SetOutputAndRead CC 12 12 (fallback Write + Read), timeout 1200 ms  
Reply: Reply CC 12 12 00 00 [5] left % [6] right % [7] case %. Each level valid if 1..100 (0 = not reported). percent = min(left,right) if both else whichever valid; detail 'L x%, R y%, case z%'. FF AA (asleep) or both L/R invalid => asleep. Verified against Armoury Crate (L99/R99/case 86); case level is last reported, not live. Sub 07 answers unrelated data on this dongle

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| ASUS ROG | ROG Cetra Open Wireless (SpeedNova USB-C dongle) | 0B05:1CAC | headset |

## rongyuan.cpp

### Rongyuan 2.4G receiver feature report F7 (keyboard+mouse slots) (Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic)) - hid_feature

Request: SetFeature of featLen() bytes zero-filled with cmd[1]=F7: 00 F7 00 ... (report ID 0)  
Reply: GetFeature(0), size>=7 and (r[2]\|r[3]\|r[4]\|r[5]\|r[6])!=0. Layout [0]=00 [1]=ok [2] keyboard %, [3] mouse %, [4] keyboard offline, [5] mouse offline. Slot skipped when its offline byte !=0 (slot 0 keyboard uses r[4], slot 1 mouse r[5]); percent = level if 1..100 (else unknown). Names from receiver product string stripped of link words (2.4G, 2.4GHZ, 8K,4K,2K,1K, RECEIVER, WIRELESS, DONGLE, USB)

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 0DB0:197E | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 0DB0:8E9A | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 145F:0376 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 145F:038D | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 14A5:C045 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 25AA:2008 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 25AA:4008 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 25AA:4018 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4011 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4014 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4017 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4021 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4027 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan receiver; Attack Shark R3 mouse (shared with AJAZZ AJ179 Pro etc.) | 3151:402D | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:4038 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan receiver; Akko Air 01 keyboard (if product string contains 'Akko') | 3151:5006 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5007 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5008 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5020 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5026 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:502B | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5031 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5037 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan receiver; MonsGeek 2.4G Wireless Keyboard (graceSec 1800 for keyboard slot) | 3151:5038 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:503D | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:503F | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5040 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5042 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5045 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:504B | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:504E | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5050 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5052 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:5055 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 3151:505A | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E0 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E1 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E2 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E6 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E7 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3E8 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3F5 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3F6 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3F7 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3FB | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3FC | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 342D:E3FD | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 347A:A302 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 347A:A305 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A205 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A217 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A220 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A223 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A226 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A229 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A234 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A237 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A251 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A263 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A268 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A311 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A314 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A319 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A322 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A329 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 374A:A355 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 379A:1804 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 379A:1807 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 38A9:0002 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 38EE:0000 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 38EE:0002 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 38EE:0039 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A04 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A08 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A0E | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A13 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A25 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A2B | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:1A34 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:2017 | other |
| Attack Shark, Ajazz, MonsGeek, Akko, MSI, Rongyuan (generic) | Rongyuan-protocol 2.4G receiver (Attack Shark/Ajazz/MonsGeek/Akko etc.; keyboard slot + mouse slot) | 391D:2A05 | other |

## royal_kludge.cpp

### Royal Kludge MG6 Pro 'QiWang' protocol (GET_BATTER_VOL) (Royal Kludge) - hid_output+input

Request: Write 5 bytes (zero-padded to 64+report ID): 00 01 01 02 01 (report ID 00; [0] msg type 1 TYPE_CFG_REMOTE_PARAM, [1] main cfg 1 SYS_CTRL / data length 0 in high nibble, [2] sub cfg 2 GET_BATTER_VOL, [3] property byte bit0 = READ). Flush before each attempt  
Reply: Read (>=11 bytes) until (r[0]&0x1F)==01 && (r[1]&0x0F)==01 && r[2]==02 (other notifications skipped). answered=true. r[3] bit 4 = access_res (0 => mouse did not answer; asleep). percent = r[6] \| r[7]<<8 (>100 rejects); mV = r[4] \| r[5]<<8 (little endian; shown only 3000..4500); r[8..9] temperature unused; plugged = r[10]!=0; charging = plugged \|\| cable pid. If receiver answered but mouse did n

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Royal Kludge | RK MG6 Pro 2.4 GHz dongle (page FF00:0001) | 2E3C:00A6 | mouse |
| Royal Kludge | RK MG6 Pro 2.4 GHz dongle (page FF00:0001) | 2E3C:00E6 | mouse |
| Royal Kludge | RK MG6 Pro USB cable (page FFF2:0001) | 2E3C:00A5 | mouse |
| Royal Kludge | RK MG6 Pro USB cable (page FFF2:0001) | 2E3C:00E5 | mouse |

## scyrox.cpp

### Scyrox V12M profile read (08 01) (Scyrox) - hid_output+input

Request: Write (output report) 64 bytes: 08 01 00*61 09; req[0]=08 report id, req[1]=01 read profiles, req[63]=09 = low byte of (08+01). Flush before write.  
Reply: Stream of 64-byte input reports; only r[0]==08 && r[1]==01 frames considered. r[3]==0 ends stream (or echo). Active-profile frame requires r[62]!=1, r[4]<=3, r[4]==r[5], r[7] in 1..5. Battery percent = r[20] (if >100 abort). No charging flag; sleeping/off mouse = no valid reply -> skipped.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Scyrox | Scyrox V12M (2.4 GHz receiver) | 395A:0006 | mouse |

## semico.cpp

### Semico AA 55 CC 33 status query (0x0E) (Attack Shark, AJAZZ, Semico) - hid_output+input

Request: Write 65 bytes: 00 AA 55 CC 33 0E then zeros (report ID 0, command 0x0E). Flush first.  
Reply: Skip reports until r[0..4]==AA 55 CC 33 0E (n>=7). r[5]=percent, r[6]=state. state==0 -> offline (answered, not online); state>3 or percent>100 -> invalid; else percent used directly. Charging NOT inferred (state=1 seen both charging and on battery).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Attack Shark, AJAZZ, Semico | 2.4 GHz dongle (Attack Shark X98 / AJAZZ AK820 Max Plus) | 1A2C:8FFF | keyboard |
| Attack Shark, AJAZZ, Semico | Attack Shark X98 (USB cable) | 1A2C:A034 | keyboard |
| Attack Shark, AJAZZ, Semico | AJAZZ AK820 Max Plus (USB cable) | 1A2C:A036 | keyboard |

## sonix.cpp

### SONiX 2.4G dongle battery (20 01) (AJAZZ, AULA, SONiX) - hid_output+input

Request: Write 33 bytes: 00 20 01 00*29 SUM; req[32]=sum of req[1..31] (the 31 payload bytes before it) & 0xFF (=0x21 since only 20+01 nonzero). Flush first.  
Reply: Skip until r[0]==20 && r[1]==01 && r[2]==00 (n>=4; checksum not checked); level=r[3] percent. connected = level in 1..100 (0 = keyboard off / out of range / other mode); percent=level only when connected.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| AJAZZ, AULA, SONiX | AJAZZ AK820 MAX / AULA F108 Pro 2.4G dongle | 05AC:024F | keyboard |
| AJAZZ, AULA, SONiX | AJAZZ AK980 V2 / some AK820 Pro 2.4G dongle | 0C45:FEFE | keyboard |
| AJAZZ, AULA, SONiX | AJAZZ AK820 Pro receiver | 0C45:FDFD | keyboard |

## sony_inzone.cpp

### Sony INZONE tunnelled command layer (event 04 battery GET) (Sony) - hid_output+input

Request: Write 64 bytes: 02 0C 01 00 FC 08 96 C3 41 04 01 <tid lo> <tid hi> <sum> 00*50. [1]=12 byte count, [2]=01 HCI cmd, [3..4]=00 FC vendor opcode FC00, [5]=08, [6..7]=96 C3, [8]=41 PC->headset, [9]=04 battery info, [10]=01 GET. tid is a static counter (pre-incremented, min 2). sum = (req[6]+...+req[12])  
Reply: Event frame: b[0]==02, len=b[1] in 12..62, b.size>=len+2, b[2]==04, b[3]==FF, b[5]==00, b[6..7]==96 C3, (b[8]>>4)==1, checksum: sum(b[5..len]) &0xFF == b[len+1]. event id=b[9] must be 04, tid=b[11]\|b[12]<<8 must equal sent tid, type=b[10] must be 10 (RET) or A0 (notification); payload=b[13..len]. Headsets (payload>=2): p[0]=charging flag(!=0), p[1]=percent, FF=headset off (not connected, percent 

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Sony | Sony INZONE H9 II | 054C:0FA8 | headset |
| Sony | Sony INZONE H5 | 054C:0EBF | headset |
| Sony | Sony INZONE Buds dongle | 054C:0EC2 | headset |

## sprime.cpp

### Sprime PM1 feature report 05 cmd 15 (Sprime, Ninjutso-style) - hid_feature

Request: SetFeature 32 bytes: 05 15 00 00 01 00*27 (report 5, cmd 15 status query).  
Reply: GetFeature(05): require size>=13, r[0]==05, r[1]==15, r[9]<=100. r[9]=percent, r[10]=charging, r[11]=fully charged (-> 100%), r[12]=online (receiver only; cable always connected). Not connected -> percent -1. charging = connected && r[10]!=0 && !full. Indices include report ID.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Sprime, Ninjutso-style | Sprime PM1 cable (black) | 1915:AC11 | mouse |
| Sprime, Ninjutso-style | Sprime PM1 cable (white) | 1915:AC12 | mouse |
| Sprime, Ninjutso-style | Sprime PM1 cable (red) | 1915:AC13 | mouse |
| Sprime, Ninjutso-style | Sprime PM1 receiver | 1915:AC1C | mouse |
| Sprime, Ninjutso-style | Sprime PM1 receiver | 1915:AD8C | mouse |

## steam_controller.cpp

### Valve Steam Controller passive battery reports (Valve) - hid_input_passive

Request: none (listens to input reports)  
Reply: Legacy (1142): needs r[0]==01, r[1]==00, r[2]==04, r[3]==11 (decimal 11 = 0x0B), r[14]<=100 -> percent=r[14]. Others: r[0]==0x43, r[2]<=100 -> percent=r[2], charging = (r[1]==2). Reports <15 bytes skipped. Key = steam:<pid>:FNV-1a hash of path (basis 2166136261, prime 16777619).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Valve | Steam Controller (2015) wireless adapter | 28DE:1142 | controller |
| Valve | Steam Controller (2026) USB cable | 28DE:1302 | controller |
| Valve | Steam Controller (2026) Bluetooth | 28DE:1303 | controller |
| Valve | Steam Controller puck (2026) | 28DE:1304 | controller |
| Valve | Steam Controller internal receiver | 28DE:1305 | controller |

## steelseries.cpp

### Arctis 1 / 1 Xbox / 7X (06 12) (SteelSeries) - hid_output+input

Request: Write {06 12} (report id 06, cmd 12)  
Reply: Need >=4 bytes: r[2]==01 -> offline; r[3] = percent (Clamp100).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis 1 Wireless | 1038:12B3 | headset |
| SteelSeries | Arctis 1 Wireless | 1038:12B6 | headset |
| SteelSeries | Arctis 1 Wireless | 1038:12D7 | headset |

### Arctis 7 / 7 2019 / Pro 2019 (06 18) (SteelSeries) - hid_output+input

Request: Write {06 18}  
Reply: Need >=3 bytes: r[2]=percent (Clamp100); connected = r[2]!=0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis 7 | 1038:1260 | headset |
| SteelSeries | Arctis 7 (2019) | 1038:12AD | headset |
| SteelSeries | Arctis Pro (2019) | 1038:1252 | headset |

### Arctis 9 (00 20) (SteelSeries) - hid_output+input

Request: Write {00 20}  
Reply: Need >=5 bytes: r[3] raw 0x64..0x9A mapped linearly to 0..100 (MapTo100 clamp); charging = r[4]==01.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis 9 | 1038:12C2 | headset |

### Arctis Pro Wireless (41 AA / 40 AA) (SteelSeries) - hid_output+input

Request: Write {00 41 AA} (report id 0 first; fallback {41 AA} if no reply) -> online status; then {00 40 AA} (fallback {40 AA}) -> level  
Reply: r[0]==02 offline (04 online). If online: second reply r[0] level 0..4 -> MapTo100(r[0],0,4). No charging.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis Pro Wireless | 1038:1290 | headset |

### Arctis Nova Pro Wireless (06 B0) (SteelSeries) - hid_output+input

Request: Write {06 B0}  
Reply: Need >=16 bytes: r[15]==01 offline, r[15]==02 charging; level r[6] 0..8 -> MapTo100(r[6],0,8).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis Nova Pro Wireless | 1038:12E0 | headset |
| SteelSeries | Arctis Nova Pro Wireless | 1038:225D | headset |

### Arctis Nova family / 7+ / Nova 3P / Nova 5 / GameBuds (00 B0) (SteelSeries) - hid_output+input

Request: Write {00 B0} (report id 0, cmd B0) -> status block  
Reply: Need >=7 bytes. 7+ (220E,2212,2216,2236): connected r[1]!=01, percent MapTo100(r[2],0,4), charging r[3]==01. Nova 3P/Nova 5 (2269,226D,2232,2253): connected r[1]!=02, percent Clamp100(r[3]), charging r[4]==01. GameBuds (230A): bud present if r[3]==03 (level r[5]) / r[4]==03 (level r[6]); lowest present level, connected = any present. Others (Nova 7/7X/7P): connected r[3]!=00, charging r[3] in {01,

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis 7+ | 1038:220E | headset |
| SteelSeries | Arctis 7+ | 1038:2212 | headset |
| SteelSeries | Arctis 7+ | 1038:2216 | headset |
| SteelSeries | Arctis 7+ | 1038:2236 | headset |
| SteelSeries | Arctis Nova 3P Wireless | 1038:2269 | headset |
| SteelSeries | Arctis Nova 3P Wireless | 1038:226D | headset |
| SteelSeries | Arctis Nova 5 | 1038:2232 | headset |
| SteelSeries | Arctis Nova 5 | 1038:2253 | headset |
| SteelSeries | Arctis GameBuds | 1038:230A | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:2202 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22A1 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:227E | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:2206 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:2258 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:229E | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22AD | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:223A | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22A9 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:227A | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22A4 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22A5 | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:220A | headset |
| SteelSeries | Arctis Nova 7 / 7X / 7P variant | 1038:22A7 | headset |

### Aerox / Prime Wireless echo query (92 cable / D2 receiver) (SteelSeries) - hid_output+input

Request: Write {00 92} on cable PIDs, {00 D2} on receiver PIDs (report id 0); resent every 100 ms until echo, within 1 s deadline  
Reply: First input report with r[0]==cmd and size>=2 (>=3 for Gen 2 pids 1890/1892); 40 FF reply aborts (mouse off). Steps layout: lvl=r[1]&7F; 0 = off/asleep (dropped); lvl<=21 -> percent=(lvl-1)*5; charging = r[1]&80. Gen 2 layout: r[1]>02 rejected; r[1] 00 battery/01 charging/02 charged on cable (charging=r[1]!=0); r[2] percent 0..100 (FF=not measured -> unknown); receiver 00 00 = off (dropped).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | SteelSeries Aerox 3 Wireless (2.4 GHz receiver) | 1038:1838 | mouse |
| SteelSeries | SteelSeries Aerox 3 Wireless (cable) | 1038:183A | mouse |
| SteelSeries | SteelSeries Aerox 3 Wireless CS2 Dragon Lore Edition (2.4 GHz receiver) | 1038:1878 | mouse |
| SteelSeries | SteelSeries Aerox 3 Wireless CS2 Dragon Lore Edition (cable) | 1038:187A | mouse |
| SteelSeries | SteelSeries Aerox 3 Wireless Gen 2 (2.4 GHz receiver) | 1038:1890 | mouse |
| SteelSeries | SteelSeries Aerox 3 Wireless Gen 2 (cable) | 1038:1892 | mouse |
| SteelSeries | SteelSeries Aerox 5 Wireless (2.4 GHz receiver) | 1038:1852 | mouse |
| SteelSeries | SteelSeries Aerox 5 Wireless (cable) | 1038:1854 | mouse |
| SteelSeries | SteelSeries Aerox 9 Wireless (2.4 GHz receiver) | 1038:1858 | mouse |
| SteelSeries | SteelSeries Aerox 9 Wireless (cable) | 1038:185A | mouse |
| SteelSeries | SteelSeries Prime Wireless (2.4 GHz receiver) | 1038:1840 | mouse |
| SteelSeries | SteelSeries Prime Wireless (cable) | 1038:1842 | mouse |

### Rival 3 Wireless / Rival 650 (AA 01) (SteelSeries) - hid_output+input

Request: Write {00 AA 01}  
Reply: Need >=3 bytes: r[0]=percent (Clamp100), r[2]!=0 charging. Rival 650 shares key steelseries:172B between cable and receiver; cable reading wins on duplicate.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Rival 3 Wireless | 1038:1830 | mouse |
| SteelSeries | Rival 3 Wireless Gen 2 | 1038:1872 | mouse |
| SteelSeries | Rival 650 Wireless (cable) | 1038:172B | mouse |
| SteelSeries | Rival 650 Wireless (2.4 GHz receiver) | 1038:1726 | mouse |

### Rival Pro (92) (SteelSeries) - hid_output+input

Request: Write {00 92}  
Reply: Loop until report with r[0]==92 && r[1]==00 (size>=3): r[2]=mouse percent (>100 rejected); r[3] flag and r[4] spare battery % ignored. via 'UWB base station'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Rival Pro (UWB base station) | 1038:1880 | mouse |

## steelseries_elite.cpp

### SteelSeries Arctis Nova Elite base station (01 B0) (SteelSeries) - hid_output+input

Request: Write 64 bytes: 01 B0 00*62 (report 01, cmd B0). Only this status request.  
Reply: Reads 30 ms slices across all handles (n>=5). Direct reply r[0]==01 && r[1]==B0 && n>15: level=r[6] (<=100), charging = r[15]==02, power=r[14]. Pushed frames: 07 B7 -> level=r[2] (<=100), charging=r[4]==02; 07 B5 -> power=r[4]. power==01 = headset off (nothing reported); power==02 = on cable (charging). Needs level>=0.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| SteelSeries | Arctis Nova Elite base station | 1038:2244 | headset |

## switch_pro.cpp

### Switch Pro full input report 0x30 (passive) (Nintendo, GameSir) - hid_input_passive

Request: none (listens)  
Reply: Report r[0]==30, size>=13: level = (r[2]&E0)>>5 (0..4, >4 rejected); percent = 25*level; levelText Empty/Critical/Low/Medium/Full; charging = (r[2]&10)!=0 && level<4. Key from FNV-1a path hash (basis 2166136261, prime 16777619).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Nintendo, GameSir | Nintendo Switch Pro Controller / GameSir Tarantula Pro receiver in Switch mode | 057E:2009 | controller |

## turtlebeach.cpp

### Turtle Beach Stealth 700 Gen 3 RACE/CoAP GSI (Turtle Beach) - hid_output+input

Request: Write 62-byte output report: 06 <len> 00 <RACE bytes> zero padded (len = count of RACE bytes). Step 1: 06 06 00 05 5A 02 00 42 99 (enable CoAP client). Sleep 300 ms. Step 2: 06 0E 00 05 5A 0A 00 02 99 40 01 00 01 B3 47 53 49 ('GSI').  
Reply: GetInputReport(07) repeatedly: r[0]==07, n=r[1] (clamped to size-3), payload bytes from r[3..]; appended to string; looks for "GSI" then last "240":"<digits>" value <=100 = battery percent. Charging not reported. No answer -> asleep=true (last value kept).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Turtle Beach | Stealth 700X Gen 3 transmitter | 10F5:2251 | headset |
| Turtle Beach | Stealth 700PC Gen 3 transmitter | 10F5:2262 | headset |
| Turtle Beach | Stealth 700 Gen 3 on USB cable | 10F5:2253 | headset |

## vaxee.cpp

### VAXEE feature report 0E A5 (battery 0B / charging 10) (VAXEE, ZYGEN) - hid_feature

Request: SetFeature 64 bytes: 0E A5 <cmd> 01 01 00*59; cmd 0B = battery, 10 = charging; byte 3 = 01 READ (never 02 WRITE).  
Reply: After Sleep 100 ms GetFeature(0E): size>=6, r[0]==0E, r[1]==A5, r[2]==cmd, r[4]==1; value=r[5]. Battery r[5]<=20 -> percent = r[5]*5. Charging query r[5]!=0 (failure there ignored). Emits disconnected 'gone' entry when previously-good collection path vanishes.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| VAXEE, ZYGEN | VAXEE 4K receiver | 3057:1002 | mouse |
| VAXEE, ZYGEN | VAXEE 8K receiver | 3057:2002 | mouse |
| VAXEE, ZYGEN | ZYGEN NP-01S V2 Wireless (USB cable) | 3057:1011 | mouse |

## vgn.cpp

### VGN ZHOU (V HUB) battery 55 65 (VGN) - hid_output+input

Request: SetOutputAndRead output report: 55 65 01 (report id 55, 65 read battery, 01); rest zero.  
Reply: Input report: r[0]==55 && r[1]==65 -> percent=r[2]; or unnumbered r[0]==65 -> percent=r[1]; must be <=100. Charging always false.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| VGN | VGN OMNISOUND (ZHOUTING) 2.4 GHz dongle | 372E:10BB | headset |

## via_dongle.cpp

### PMO Hub raw HID (AA 10/30/11) (PMO, WOBKEY) - hid_output+input

Request: Write frames [00][AA][cmd][00][00][len]00..., size 1+payload. START AA 10 00 00 <len> (len=payload-8: 0x18 dongle, 0x38 cable); GET_BATTERY AA 30 00 00 18; STOP AA 11 00 00 <len>. Session: START -> GET_BATTERY -> STOP.  
Reply: Reply recognised by echo (AA cmd 00 00) and length >= echo+6; OK when r[7]==55 (0F = error). START reply on dongle: r[9..10]==36B0 LE and r[11..12] = paired keyboard PID (LE). Battery = r[8] (<=100) of GET_BATTERY reply. Charging byte (after percent) not used. Key via:36B0:<keyboard pid>; names WAVE 75, Aurora 80, PMO P75, PMO 80.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| PMO, WOBKEY | PMO / WOBKEY Wave 75 RGB (cable) | 36B0:3009 | keyboard |
| PMO, WOBKEY | PMO Aurora 80 (cable) | 36B0:3004 | keyboard |
| PMO, WOBKEY | PMO P75 (cable) | 36B0:302B | keyboard |
| PMO, WOBKEY | PMO 80 (cable) | 36B0:3012 | keyboard |
| PMO, WOBKEY | Wireless 2.4G Dongle (shared; PMO Hub / URX Core75 / EVO80) | 36B0:3002 | keyboard |

### VIA custom value 7 battery (URX Core75 / EVO80) (URX, EVO80) - hid_output+input

Request: Write 33 bytes: 00 08 00 07 00*29 (report id 0, VIA custom get 0x08, channel 0, value 7).  
Reply: Reply echo 08 00 07; level r[3] must be 1..100 (FF = unhandled -> -1). No charging. Name from product string with ' 2.4G'/' Wireless' suffix stripped; 'Dongle' -> 'Wireless keyboard'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| URX, EVO80 | Wireless 2.4G Dongle (URX Core75 / EVO80) | 36B0:3002 | keyboard |

## wlmouse.cpp

### WLMouse feature report 0 cmd 02 02 00 83 (WLMouse) - hid_feature

Request: SetFeature 65 bytes: 00 00 00 02 02 00 83 00*58 (report id 0).  
Reply: GetFeature(0): size>=9, need r[3]==02, r[4]==02, r[6]==83; r[1]==A0 -> asleep; r[1] in A1/A2 -> answered (other values = own echo, keep reading); r[8]=percent (>100 invalid), r[7]==01 charging. No checksum.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| WLMouse | WLMouse Sword X 8K (cable) | 36A7:A879 | mouse |
| WLMouse | WLMouse Beast X 8K (cable) | 36A7:A884 | mouse |
| WLMouse | WLMouse Beast G (cable) | 36A7:A861 | mouse |
| WLMouse | WLMouse WLMouse mouse (cable) | 36A7:A866 | mouse |
| WLMouse | WLMouse WLMouse mouse (cable) | 36A7:A867 | mouse |
| WLMouse | WLMouse Beast X Pro (cable) | 36A7:A871 | mouse |
| WLMouse | WLMouse Beast X V2 8K receiver | 36A7:A856 | mouse |
| WLMouse | WLMouse Beast G 8K receiver | 36A7:A860 | mouse |
| WLMouse | WLMouse Beast X Mini Pro receiver | 36A7:A868 | mouse |
| WLMouse | WLMouse Beast X Pro receiver | 36A7:A870 | mouse |
| WLMouse | WLMouse Sword X 8K receiver | 36A7:A878 | mouse |
| WLMouse | WLMouse Beast MAX receiver | 36A7:A880 | mouse |
| WLMouse | WLMouse Beast X 8K receiver | 36A7:A883 | mouse |
| WLMouse | WLMouse Beast X Mini receiver | 36A7:A885 | mouse |

## xenta_protocol.cpp

### Xenta receiver broadcast frame parser (03 model event state level) (Delux, Attack Shark, Inphic, ARDOR) - hid_input_passive

Request: none (push-only)  
Reply: ParseBatteryReport: size>=5, b[0]==03, b[2] in {40,41}; model=b[1], event=b[2], state=b[3], level=b[4]. Interpretation (model table, state 2 full / 3 charging, tens scaling for model 10) is in misc_mice.cpp.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Delux, Attack Shark, Inphic, ARDOR | Xenta receiver (Delux M900 Pro / Attack Shark / ARDOR Fury V2) | 1D57:FA60 | mouse |
| Delux, Attack Shark, Inphic, ARDOR | Xenta receiver (Delux M900 Pro / Inphic IN10R MAX) | 1D57:FA65 | mouse |
| Delux, Attack Shark, Inphic, ARDOR | Xenta mouse cable | 1D57:FA55 | mouse |
| Delux, Attack Shark, Inphic, ARDOR | Xenta mouse cable | 1D57:2155 | mouse |

## xinput.cpp

### Windows.Gaming.Input RawGameController battery (WGI) (Microsoft, GameSir) - xinput

Request: none (WinRT calls: RawGameController.RawGameControllers, IGameControllerBatteryInfo.TryGetBatteryReport)  
Reply: percent = Clamp100(RemainingCapacityInMilliwattHours*100/FullChargeCapacityInMilliwattHours); requires full>0 and status != NotPresent; charging = status==Charging; name from DisplayName (3537 -> 'GameSir controller'). Key xbox:<pid>:<index>.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Microsoft, GameSir | Any Xbox controller known to Windows (any PID) | 045E:* | controller |
| Microsoft, GameSir | GameSir in Xbox GIP mode (e.g. 105E G7 Pro receiver) | 3537:* | controller |

### XInput battery information fallback (Microsoft) - xinput

Request: none (XInputGetBatteryInformation for BATTERY_DEVTYPE_GAMEPAD and HEADSET; xinput1_4.dll then xinput9_1_0.dll)  
Reply: Ignores DISCONNECTED and WIRED types; headset UNKNOWN ignored; headset mirroring pad's type+level ignored; gamepad skipped if BT Xbox or WGI already precise. Level -> percent/text: EMPTY 5 'Empty', LOW 25 'Low', MEDIUM 60 'Medium', else 100 'Full'.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Microsoft | Any XInput pad/headset on slots 0..3 | *:* | controller |

## zenith.cpp

### Zenith Pro 08 04 status with 0x55 checksum (Zenith) - hid_output+input

Request: Write 17 bytes: 08 04 00*14 49; checksum req[16]=0x49 = (0x55 - sum(bytes 0..15)) & FF = 0x55-0x0C.  
Reply: size==17, r[0]==08, r[1]==04, r[6]<=100; byte sum of whole report must be 0x55 mod 256. percent=r[6], charging=r[7]!=0, millivolts=(r[8]<<8)\|r[9].

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| Zenith | Zenith Pro (2.4 GHz receiver) | 260D:1114 | mouse |
| Zenith | Zenith Pro (USB cable) | 260D:1143 | mouse |

## zowie.cpp

### ZOWIE EC-CW (A5 03) (BenQ ZOWIE) - hid_output+input

Request: Write {00 A5 03} (unnumbered, padded to 65 bytes).  
Reply: r[0]\|(r[1]<<8) = millivolts (0 = not linked -> disconnected; else must be 3000..4500); r[2] percent if 1..100 else voltage curve. Cable pid 8005 charging=true.

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| BenQ ZOWIE | ZOWIE EC1/EC2/EC3-CW receiver | 04A5:8006 | mouse |
| BenQ ZOWIE | ZOWIE EC-CW (USB cable) | 04A5:8005 | mouse |

### ZOWIE DW / U2 (08 B4 15 -> report 09) (BenQ ZOWIE) - hid_output+input

Request: Write {08 B4 15} to FF03 collection (16-byte report).  
Reply: First input report r[0]==09 (size>=5); reject if r[1]==E6 or r[4]!=C8. mV=(r[1]*256+r[2])*10; mv==0 -> disconnected. percent via Interpolate: 4200->100, 4000->75, 3890->50, 3760->25, 3680->10, 3500->0. Charging: cable PIDs (not 800A/8008) always; receivers by voltage trend (initial charging if mv>=4250; charging when mv>=trough+50; stops when mv<=peak-20).

| Brand | Model | VID:PID | Kind |
|---|---|---|---|
| BenQ ZOWIE | ZOWIE DW series receiver (U2-DW, S2-DW...) | 04A5:800A | mouse |
| BenQ ZOWIE | ZOWIE U2 receiver | 04A5:8008 | mouse |
| BenQ ZOWIE | DW cable PIDs (any other pid with FF03/FF04 collections) | 04A5:* | mouse |
