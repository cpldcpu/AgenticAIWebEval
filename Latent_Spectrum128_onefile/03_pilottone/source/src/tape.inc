; written by gen/tables.py
sizes:
 DB 96,low vu
 DB 80,low vu
 DB 46,low vu
 DB 28,low vu
 DB 60,low vv
 DB 48,low vv
 DB 34,low vv
 DB 26,low vv
 DB 14,low vv
 DB 0
CORNERS EQU 20
corners:
 DB 6,54,0,54,0,48,6,48,18,66,12,66,12,84,18,84,18,78,12,78,12,90,18,90,30,102,24,102,24,96,30,96,30,48,30,72,24,72,24,48
PART28 EQU 36
back_u:
 DB 0,48,0,54
 DB 6,48,6,54
back_v:
 DB 0,48,6,48
 DB 0,54,6,54
poly_body:
 DB 0,2,4,6,255
poly_u:
 DB 2,4,64,66,255
 DB 0,6,64,66,255
poly_v:
 DB 6,4,68,70,255
 DB 0,2,68,70,255
poly_c:
 DB 8,10,12,14,255
 DB 16,18,20,22,255
 DB 24,26,28,30,255
 DB 32,34,36,38,255
 DB 40,42,44,46,255
 DB 48,50,52,54,255
 DB 255
