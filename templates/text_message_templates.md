# Text Message Templates

Rates come from the **TEXT MSG** tab of the "Message Formate" Google Sheet, matched by the
template name (column "Name") and the product code. The first `{#var#}` is the date and time
(e.g. `11/12 10AM`). Rates are written right after the product code, with no space.

**Rule:** if a rate is missing (blank) or negative (has a `-`), leave it empty: write only the
product code (e.g. `DP`) with nothing after it. A rate of 0 is also treated as missing.

## give me text message of MCX of 10 AM

```
{#var#}
MANDI
INGOT{#var#}
SCRAP{#var#}
MELT{#var#}

MCX
GLD{#var#}
SIL{#var#}
ALU{#var#}
COP{#var#}
NKL{#var#}
LED{#var#}
ZNC{#var#}
${#var#}
QUICK STEEL
9888111439
```

## give me text message of PIG IRON PRICE of 11 AM

```
{#var#}
INGT
MGG{#var#}
BVN{#var#}
MJF{#var#}
RP{#var#}

SCRP
MGG{#var#}
MELT{#var#}
BVN{#var#}
DL{#var#}
RP{#var#}

PIG IRN
BAT{#var#}
JLN{#var#}
LUD{#var#}
QUICK STEEL
```

## give me text message of FINISHED GOODS of 11:45 AM

```
{#var#}
MGG
FINISH
AGL{#var#}
T-IRN{#var#}
Z-SEC{#var#}
GRDR{#var#}
CHNL{#var#}
RND{#var#}
PTRA{#var#}
G-PIPE{#var#}

C.I.
TOKA{#var#}
IMP{#var#}
QUICK STEEL
9888111439
```

## give me text message of scrap of 12 PM

```
{#var#}
SCRAP
MGG{#var#}
MELT{#var#}
ALG{#var#}
DP{#var#}
GZB{#var#}
HYD{#var#}
IND(M){#var#}
IND(O){#var#}
JP{#var#}
JLN(S){#var#}
JLN(M){#var#}
KP{#var#}
KOL{#var#}
MUM{#var#}
MJF{#var#}

INGOT
MGG{#var#}
HP{#var#}
JMU{#var#}
QUICK STEEL
9888111439
```

## give me text message of BILLET of 1 PM

```
{#var#}
BILLET
MGG{#var#}
BVN{#var#}
BWI{#var#}
DP{#var#}
GOA{#var#}
IND{#var#}
HYD{#var#}
JMU{#var#}
KOL{#var#}
LUD{#var#}
MJF{#var#}
MUM{#var#}
RP{#var#}
QUICK STEEL
```

## give me text message of INGT of 1:05 PM

```
{#var#}
INGT
MGG{#var#}
BVN{#var#}
BWI{#var#}
DP{#var#}
GOA{#var#}
IND{#var#}
KOL{#var#}
MJF{#var#}
MUM{#var#}

SCRP
MGG{#var#}
BWI{#var#}
LUD{#var#}
QUICK STEEL
9888111439
```

## give me text message of SPONGE Pellet of 1:45 PM

```
{#var#}
SPONGE IRON
MGG{#var#}
DP{#var#}
RP{#var#}
RG{#var#}
RK{#var#}
JP{#var#}
BELARY{#var#}

PELLET
DP{#var#}
RP{#var#}
HYD{#var#}
RG{#var#}
BELARY{#var#}
QUICK STEEL
```

## give me text message of TMT of 02 PM

```
{#var#}
TMT 12MM
MGG{#var#}
BVN{#var#}
DP{#var#}
IND{#var#}
JLN{#var#}
KOL{#var#}
MJF{#var#}
RG{#var#}
RP{#var#}

INGT
MGG{#var#}
JP{#var#}

SCRP
MGG{#var#}
QUICK STEEL
```

## give me text message of HR AND CR COIL of 04 PM

```
{#var#}
HRC
DP{#var#}
JP{#var#}
KOL{#var#}
MUM{#var#}

CRC
DP{#var#}
JP{#var#}
KOL{#var#}
MUM{#var#}

MANDI
INGT{#var#}
SCR{#var#}
MLTG{#var#}
BILLET{#var#}
QUICK STEEL
9888111439
```

## give me text message of INGOT of 05 PM

```
{#var#}
INGT
MGG{#var#}
JP{#var#}
MJF{#var#}
RG{#var#}
RK{#var#}
AHM{#var#}
ALG{#var#}
KP{#var#}
RP{#var#}
GZB{#var#}

SCRP
MGG{#var#}
MELT{#var#}
RP{#var#}
QUICK STEEL
```

## give me text message of INGOT AND SCRAP of 06 PM

```
{#var#}
INGT
MGG{#var#}

SCRP
MGG{#var#}
AHM{#var#}
BWI{#var#}
DL{#var#}
DP{#var#}
GZB{#var#}
JP{#var#}
JMU{#var#}
KP{#var#}
KOL{#var#}
MJF{#var#}
QUICK STEEL
9888111439
```

## give me text message of INGOT SCRAP and BILLET of 07 PM

```
{#var#}
INGOT
MGG{#var#}
BVN{#var#}
DP{#var#}
GZB{#var#}
GOA{#var#}
JP{#var#}
KOL{#var#}
MJF{#var#}
RP{#var#}

SCRAP
MGG{#var#}
MELT{#var#}
RP{#var#}
QUICK STEEL
9888111439
```
