import cairosvg,sys
def build(L):
    es=L=='es'; t=lambda a,b:a if es else b
    s=[];a=s.append
    NET,SYM,RED,BLU,GR='#0a7a3b','#111','#c41e1e','#1d4e89','#666'
    W_,H_=2640,2900
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}"><rect width="{W_}" height="{H_}" fill="#fff"/><rect x="20" y="20" width="{W_-40}" height="{H_-40}" fill="none" stroke="#111" stroke-width="3"/>')
    def T(x,y,tx,sz=20,c=SYM,an='start',w='normal'):a(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{sz}" fill="{c}" text-anchor="{an}" font-weight="{w}">{tx}</text>')
    def P(pts,c=SYM,w=3):a(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    def N(pts):P(pts,NET,3)
    def B(x,y,w,h,dash=False,f='#fffdf3'):a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="#111" stroke-width="3" {"stroke-dasharray=\'10 7\'" if dash else ""}/>')
    def dot(x,y):a(f'<circle cx="{x}" cy="{y}" r="6" fill="{NET}"/>')
    def GND(x,y):
        N(f'{x},{y} {x},{y+16}')
        for k,h in enumerate((20,13,6)):P(f'{x-h},{y+16+k*8} {x+h},{y+16+k*8}')
    def V5(x,y):
        P(f'{x},{y} {x},{y-20}',RED);P(f'{x-15},{y-20} {x+15},{y-20}',RED,4);T(x,y-27,'+5V',17,RED,'middle','bold')
    def VX(x,y):
        P(f'{x},{y} {x},{y-20}',RED);a(f'<polygon points="{x-13},{y-20} {x+13},{y-20} {x},{y-36}" fill="{RED}"/>');T(x,y-43,'+5V PS1',16,RED,'middle','bold')
    def MOT(x,y,r=38):
        a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#111" stroke-width="3"/>');T(x,y+r*.3,'M',r*.85,SYM,'middle','bold')
    def NC(x,y):
        P(f'{x-8},{y-8} {x+8},{y+8}',RED);P(f'{x-8},{y+8} {x+8},{y-8}',RED)
    def RH(x,y,ref,val,l=110,c=SYM):
        n=6;st=l*.7/n;x0=x+l*.15;p=[(x,y),(x0,y)]
        for k in range(n):p.append((x0+st*(k+.5),y+(-13 if k%2==0 else 13)))
        p+=[(x+l*.85,y),(x+l,y)];P(' '.join(f'{u},{v}' for u,v in p),c)
        T(x+l/2,y-22,f'{ref}  {val}',18,SYM,'middle','bold')
    def RV(x,y,l,val='',ldr=False):
        n=6;m=.12;st=l*(1-2*m)/n;p=[(x,y),(x,y+l*m)]
        for k in range(n):p.append((x+(-10 if k%2==0 else 10),y+l*m+st*(k+.5)))
        p+=[(x,y+l*(1-m)),(x,y+l)];P(' '.join(f'{u},{v}' for u,v in p))
        if ldr:
            a(f'<circle cx="{x}" cy="{y+l/2}" r="{l*.43}" fill="none" stroke="#111" stroke-width="2.5"/>')
            for d in(0,14):arrow(x-62,y+l/2-30+d,x-34,y+l/2-14+d)
        if val:T(x-18,y+l/2+4,val,16,SYM,'end')
    def arrow(x1,y1,x2,y2):
        import math
        P(f'{x1},{y1} {x2},{y2}',SYM,2.2);an=math.atan2(y2-y1,x2-x1)
        a('<polygon fill="#111" points="'+' '.join(f'{x2-r*math.cos(an+d)},{y2-r*math.sin(an+d)}' for r,d in((0,0),(10,.45),(10,-.45)))+'"/>')
    def LED(x,y,col):
        a(f'<polygon points="{x},{y-15} {x},{y+15} {x+27},{y}" fill="{col}" stroke="#111" stroke-width="2.5"/>');P(f'{x+27},{y-15} {x+27},{y+15}')
        arrow(x+10,y-18,x+22,y-34);arrow(x+22,y-16,x+34,y-32)
    def SWV(x,y,l):
        P(f'{x},{y} {x},{y+l*.28}');P(f'{x},{y+l*.72} {x},{y+l}')
        for v in(.32,.68):a(f'<circle cx="{x}" cy="{y+l*v}" r="4.5" fill="#fff" stroke="#111" stroke-width="2.5"/>')
        P(f'{x-14},{y+l*.28} {x-14},{y+l*.72}');P(f'{x-14},{y+l*.5} {x-32},{y+l*.5}');P(f'{x-32},{y+l*.36} {x-32},{y+l*.64}')
    def REED(x,y,l):
        a(f'<rect x="{x-17}" y="{y+l*.14}" width="34" height="{l*.72}" rx="17" fill="#fff" stroke="#111" stroke-width="2"/>')
        P(f'{x},{y} {x},{y+l*.34}');P(f'{x},{y+l} {x},{y+l*.66} {x-10},{y+l*.36}')
    def SPK(x,y):
        a(f'<rect x="{x}" y="{y-12}" width="24" height="74" fill="#fff" stroke="#111" stroke-width="3"/><polygon points="{x+24},{y-12} {x+60},{y-42} {x+60},{y+92} {x+24},{y+62}" fill="#fff" stroke="#111" stroke-width="3"/>')
    # titulo
    T(60,78,t('Guardián IoT: esquema eléctrico, labs 1 a 16','IoT Guardian: electrical schematic, labs 1 to 16'),38,SYM,'start','bold')
    T(60,112,t('Alimentación: 5 V por el USB del Mega. El lector U7 va a 3.3 V. El servo, el relé y el motor usan la fuente aparte PS1. Todos los GND están unidos.','Power: 5 V from the Mega USB port. Reader U7 runs at 3.3 V. The servo, relay and motor use the separate supply PS1. All GND points are connected together.'),21,GR)
    # MEGA
    MX,MR,MT,MB=1080,1520,180,2680
    B(MX,MT,MR-MX,MB-MT,f='#eef4fb')
    T(1300,900,'U1',34,BLU,'middle','bold');T(1300,945,'ELEGOO',28,BLU,'middle','bold');T(1300,982,'MEGA 2560 R3',28,BLU,'middle','bold');T(1300,1015,'ATmega2560',20,GR,'middle')
    N(f'1220,{MT} 1220,{MT-12}');V5(1220,MT-12);T(1220,MT+30,'5V',20,SYM,'middle','bold')
    N(f'1300,{MB} 1300,{MB+8}');GND(1300,MB+8);T(1300,MB-16,'GND',20,SYM,'middle','bold')
    T(1400,MT+30,'USB',20,SYM,'middle','bold');P(f'1400,{MT-40} 1400,{MT}',BLU);T(1400,MT-48,t('a la PC','to PC'),17,BLU,'middle')
    pl=lambda y,n,x='':(T(MX+14,y+7,n,21,SYM,'start','bold'),T(MX+62,y+6,x,16,GR))
    pr=lambda y,n,x='':(T(MR-14,y+7,n,21,SYM,'end','bold'),T(MR-54,y+6,x,16,GR,'end'))
    # izquierda
    X0,X1=350,680
    def mod(i,ref,name,sub,pins,vcc=True,gl='GND',vl='VCC'):
        y=180+i*218;B(X0,y,X1-X0,180)
        T((X0+X1)/2,y+80,ref,24,BLU,'middle','bold');T((X0+X1)/2,y+108,name,20,SYM,'middle','bold');T((X0+X1)/2,y+131,sub,16,GR,'middle')
        if vcc:N(f'{X0},{y+45} 280,{y+45}');V5(280,y+45);T(X0+10,y+51,vl,17)
        N(f'{X0},{y+140} 280,{y+140}');GND(280,y+140);T(X0+10,y+146,gl,17)
        for dy,lab,pin,fn in pins:
            T(X1-10,y+dy+6,lab,17,SYM,'end');N(f'{X1},{y+dy} {MX},{y+dy}');pl(y+dy,pin,fn)
    mod(0,'U2','DHT11',t('temperatura y humedad','temperature and humidity'),[(90,'S','2','')])
    mod(1,'U3','HC-SR501 (PIR)',t('movimiento','motion'),[(90,'OUT','3','')])
    def intmod(i,ref,name,pin,fn,kind):
        y=180+i*218;B(X0,y,X1-X0,180,True);xn=600
        N(f'{X0},{y+24} 280,{y+24}');V5(280,y+24);N(f'{X0},{y+158} 280,{y+158}');GND(280,y+158)
        P(f'{X0},{y+24} {xn},{y+24}');P(f'{X0},{y+158} {xn},{y+158}')
        RV(xn,y+24,62,'10 kΩ *')
        (SWV(xn,y+86,72) if kind=='sw' else REED(xn,y+86,72) if kind=='reed' else RV(xn,y+86,72,'',True))
        P(f'{xn},{y+86} {X1},{y+86}');a(f'<circle cx="{xn}" cy="{y+86}" r="5.5" fill="#111"/>')
        T(X0+18,y+68,ref,24,BLU,'start','bold');T(X0+18,y+96,name,19,SYM,'start','bold')
        T(X1-8,y+78,'S',16,SYM,'end');N(f'{X1},{y+86} {MX},{y+86}');pl(y+86,pin,fn)
        return y
    y=intmod(2,'S1',t('Botón HW-483','Button HW-483'),'4',t('(pull-up interno)','(internal pull-up)'),'sw')
    y=intmod(3,'LDR1',t('Luz HW-486','Light HW-486'),'A1','','ldr')
    mod(4,'MK1',t('Micrófono HW-485','Microphone HW-485'),t('sonido','sound'),[(60,'AO','A2',''),(125,'DO','28',t('(sin uso en el código)','(not used in code)'))],vl='+',gl='G')
    ym=180+4*218;a(f'<circle cx="445" cy="{ym+52}" r="17" fill="#fff" stroke="#111" stroke-width="3"/>');P(f'426,{ym+34} 426,{ym+70}',SYM,4)
    mod(5,'U4',t('Sensor de agua','Water sensor'),t('electrodos','electrodes'),[(60,'+','27',t('(5 V solo al leer)','(5 V only while reading)')),(125,'S','A0','')],vcc=False,gl='–')
    mod(6,'U5','HC-SR04',t('distancia','distance'),[(60,'TRIG','24',''),(125,'ECHO','25','')])
    mod(7,'U6','DS1307',t('reloj, pila CR1220','clock, CR1220 cell'),[(60,'SDA','20','I2C'),(110,'SCL','21','I2C')])
    P(f'{X1},1866 {X1+34},1866');NC(X1+34,1866);T(X1-10,1872,'SQW',17,GR,'end')
    # RC522
    V3=lambda x,y:(P(f'{x},{y} {x},{y-20}','#b8860b'),P(f'{x-15},{y-20} {x+15},{y-20}','#b8860b',4),T(x,y-27,'+3.3V',17,'#b8860b','middle','bold'))
    V3(1130,MT-12);N(f'1130,{MT} 1130,{MT-12}');T(1130,MT+30,'3.3V',20,SYM,'middle','bold')
    B(X0,1930,X1-X0,290)
    T(500,2050,'U7',24,BLU,'middle','bold');T(500,2078,'RFID-RC522',20,SYM,'middle','bold');T(500,2101,t('lector de tarjetas','card reader'),16,GR,'middle')
    N(f'{X0},1975 280,1975');V3(280,1975);T(X0+10,1981,'3.3V',17);N(f'{X0},2015 280,2015 280,1975');T(X0+10,2021,'RST',17)
    a(f'<circle cx="280" cy="1975" r="6" fill="{NET}"/>')
    N(f'{X0},2175 280,2175');GND(280,2175);T(X0+10,2181,'GND',17)
    for k,(lab,pin,ry) in enumerate([('SDA','53',2030),('SCK','52',2075),('MOSI','51',2120),('MISO','50',2165)]):
        T(X1-10,ry+6,lab,17,SYM,'end');N(f'{X1},{ry} {MX},{ry}');pl(ry,pin,t('drenador abierto','open drain') if k<3 else '')
        if k<3:
            x=760+k*110;V3(x,1950);RV(x,1950,65);P(f'{x},2015 {x},{ry}');dot(x,ry);T(x+16,1978,f'R{7+k}',16,SYM,'start','bold');T(x+16,1998,'1 kΩ',16)
    P(f'{X1},2200 {X1+34},2200');NC(X1+34,2200);T(X1-10,2206,'IRQ',17,GR,'end')
    # puerta y caja
    y=intmod((2255-180)/218,'S3',t('Contacto HW-497','Contact HW-497'),'23',t('(pull-up interno)','(internal pull-up)'),'reed')
    T(X0+18,y+122,t('puerta, con imán','door, with magnet'),16,GR)
    mod((2470-180)/218,'U8','GY-521',t('movimiento de la caja','box movement'),[(35,'SDA','39',t('I2C por software','software I2C')),(80,'SCL','40',t('I2C por software','software I2C'))])
    P(f'{X1},2620 {X1+34},2620');NC(X1+34,2620);T(X1-10,2626,'XDA XCL AD0 INT',15,GR,'end')
    # derecha: RGB
    BX,BR=1920,2280
    B(BX,190,BR-BX,250,True);T(BX+14,425,t('D1  LED RGB HW-478, cátodo común','D1  RGB HW-478, common cathode'),16,BLU,'start','bold')
    for k,(yy,pin,ref,col,n) in enumerate(((245,'5','R1','#ff5a5a','R'),(310,'6','R2','#4cd07d','G'),(375,'7','R3','#5a8bff','B'))):
        pr(yy,pin,'PWM');N(f'{MR},{yy} 1660,{yy}');RH(1660,yy,ref,'220 Ω');N(f'1770,{yy} {BX},{yy}')
        P(f'{BX},{yy} 2050,{yy}');LED(2050,yy,col);P(f'2077,{yy} 2180,{yy}');T(BX+12,yy-8,n,17,SYM,'start','bold')
    P('2180,245 2180,375');P(f'2180,310 {BR},310');a('<circle cx="2180" cy="310" r="5.5" fill="#111"/>');T(BR-10,302,'–',20,SYM,'end','bold')
    N(f'{BR},310 2350,310');GND(2350,310)
    # bocina
    ys=530;pr(ys,'8','tone()');N(f'{MR},{ys} 1660,{ys}');RH(1660,ys,'R4','220 Ω');N(f'1770,{ys} 1980,{ys}');SPK(1980,ys);N(f'1980,{ys+50} 1910,{ys+50}');GND(1910,ys+50)
    T(2060,ys+20,'LS1',24,BLU,'start','bold');T(2060,ys+46,t('Bocina','Speaker'),19,SYM,'start','bold')
    # LCD
    B(BX,680,BR-BX,560);T(2100,935,'DS1',26,BLU,'middle','bold');T(2100,965,'LCD 16x2',21,SYM,'middle','bold');T(2100,990,'(HD44780)',16,GR,'middle')
    for k,(n,p) in enumerate((('4 RS','30'),('6 E','31'),('11 D4','32'),('12 D5','33'),('13 D6','34'),('14 D7','35'))):
        yy=725+k*52;pr(yy,p);N(f'{MR},{yy} {BX},{yy}');T(BX+10,yy+6,n,17)
    for k,n in enumerate(('7 D0','8 D1','9 D2','10 D3')):
        yy=1055+k*46;P(f'{BX},{yy} {BX-34},{yy}');NC(BX-34,yy);T(BX+10,yy+6,n,17,GR)
    def rp(yy,n):T(BR-10,yy+6,n,17,SYM,'end')
    rp(735,'2 VDD');N(f'{BR},735 2350,735');V5(2350,735)
    for yy,n in((800,'1 VSS'),(870,'5 RW'),(1190,'16 K')):rp(yy,n);N(f'{BR},{yy} 2350,{yy}');GND(2350,yy)
    rp(965,'3 V0');N(f'{BR},965 2330,965');RH(2330,965,'R5','1 kΩ');N('2440,965 2500,965');GND(2500,965);T(2330,1010,t('contraste','contrast'),16,GR)
    rp(1095,'15 A');N(f'{BR},1095 2330,1095');RH(2330,1095,'R6','220 Ω');N('2440,1095 2500,1095');V5(2500,1095);T(2330,1140,t('luz de fondo','backlight'),16,GR)
    # matriz
    B(BX,1330,BR-BX,220);T(2100,1420,'DS2',26,BLU,'middle','bold');T(2100,1450,t('Matriz 8x8','8x8 matrix'),21,SYM,'middle','bold');T(2100,1475,'MAX7219',16,GR,'middle')
    for yy,n,p in((1380,'DIN','36'),(1440,'CLK','37'),(1500,'CS','38')):pr(yy,p);N(f'{MR},{yy} {BX},{yy}');T(BX+10,yy+6,n,17)
    rp(1385,'VCC');N(f'{BR},1385 2350,1385');V5(2350,1385);rp(1440,'GND');N(f'{BR},1440 2350,1440');GND(2350,1440)
    rp(1520,'DOUT');P(f'{BR},1520 2312,1520');NC(2312,1520)
    # servo y fuente
    B(BX,1640,BR-BX,200);T(2080,1730,'M1',26,BLU,'middle','bold');T(2080,1760,'Servo SG90',21,SYM,'middle','bold');T(2080,1785,t('cerradura','lock'),16,GR,'middle')
    pr(1690,'10');N(f'{MR},1690 {BX},1690');T(BX+10,1696,t('S naranja','S orange'),17)
    rp(1690,t('V+ rojo','V+ red'));rp(1800,t('GND marrón','GND brown'))
    P(f'{BR},1690 2430,1690',RED);T(2355,1680,'+5V PS1',17,RED,'middle','bold');N(f'{BR},1800 2430,1800');dot(2355,1800);GND(2355,1800)
    B(2430,1640,170,200);T(2515,1735,'PS1',24,BLU,'middle','bold');T(2515,1762,t('Fuente aparte','Own supply'),17,SYM,'middle','bold');T(2515,1785,'5.00 V / 1 A',16,GR,'middle');T(2440,1698,'+',24,RED,'start','bold');T(2440,1808,'–',24,SYM,'start','bold')
    T(2600,1870,t('El + de PS1 no se une al +5V del Mega.','PS1 + is not joined to the Mega +5V.'),17,RED,'end')
    # rele y motor
    B(BX,1910,BR-BX,260,True)
    pr(1950,'26');N(f'{MR},1950 {BX},1950');P(f'{BX},1950 1990,1950');T(BX+10,1942,'S',17)
    N(f'1850,2070 {BX},2070');VX(1850,2070);P(f'{BX},2070 2030,2070 2030,2052');T(BX+10,2062,'+',18)
    N(f'1850,2130 {BX},2130');GND(1850,2130);P(f'{BX},2130 2092,2130 2092,1950 2070,1950');T(BX+10,2122,'–',18)
    a('<rect x="1990" y="1928" width="80" height="44" fill="#fff" stroke="#111" stroke-width="2.5"/>');T(2030,1955,t('driver','driver'),15,GR,'middle')
    P('2030,1972 2030,2008');a('<rect x="2002" y="2008" width="56" height="44" fill="#fff" stroke="#111" stroke-width="3"/>');P('2002,2052 2058,2008')
    a('<line x1="2058" y1="2030" x2="2184" y2="2052" stroke="#111" stroke-width="2" stroke-dasharray="7 6"/>')
    P(f'{BR},1950 2146,1950 2146,1985');P(f'{BR},2100 2146,2100 2146,2080');P(f'{BR},2030 2220,2030');P('2220,2030 2153,2072',SYM,4)
    for x,y in((2146,1990),(2146,2075),(2220,2030)):a(f'<circle cx="{x}" cy="{y}" r="5.5" fill="#fff" stroke="#111" stroke-width="2.5"/>')
    for y,n in((1950,'NO'),(2030,'COM'),(2100,'NC')):T(BR-8,y-8,n,15,SYM,'end')
    T(2100,2158,t('K1 Relé HW-482','K1 Relay HW-482'),18,BLU,'middle','bold')
    P(f'{BR},2030 2350,2030',RED);VX(2350,2030);N(f'{BR},2100 2312,2100');NC(2312,2100)
    N(f'{BR},1950 2470,1950 2470,1992');MOT(2470,2030);N('2470,2068 2470,2100');GND(2470,2100)
    T(2520,2015,'M2',26,BLU,'start','bold');T(2520,2042,t('Motor','Motor'),19,SYM,'start','bold');T(2520,2064,t('ventilador','fan'),16,GR)
    # leyenda
    # teclado
    B(BX,2225,BR-BX,340,True)
    for k in range(8):
        y=2258+k*38;pr(y,f'A{15-k}');T(MR-74,y+6,t('fila','row') if k<4 else t('columna, pull-up','column, pull-up'),16,GR,'end')
        N(f'{MR},{y} {BX},{y}');T(BX+10,y-6,('F' if es else 'R')+str(k+1) if k<4 else f'C{k-3}',15,GR)
        if k<4:P(f'{BX},{y} 2245,{y}')
        else:P(f'{BX},{y} {2000+(k-4)*75},{y} {2000+(k-4)*75},2258')
    for r in range(4):
        for c in range(4):
            x,y=2000+c*75,2258+r*38
            a(f'<circle cx="{x}" cy="{y}" r="15" fill="#fff" stroke="#111" stroke-width="2.5"/>');T(x,y+6,'123A456B789C*0#D'[r*4+c],17,SYM,'middle','bold')
    T(BR+20,2300,'S2',24,BLU,'start','bold');T(BR+20,2328,t('Teclado 4x4','4x4 keypad'),18,SYM,'start','bold');T(BR+20,2352,t('Cada tecla une','Each key joins'),16,GR);T(BR+20,2374,t('su fila y su columna.','its row and column.'),16,GR)
    a('<g transform="translate(0 410)">')
    ly=2390;T(60,2328,t('Símbolos','Symbols'),22,SYM,'start','bold')
    RH(70,ly,'','',90);T(115,ly+48,t('resistencia','resistor'),17,SYM,'middle')
    RV(290,ly-36,72,'',True);T(290,ly+60,t('fotorresistencia','photoresistor'),17,SYM,'middle')
    P(f'420,{ly} 450,{ly}');LED(450,ly,'#fff');P(f'477,{ly} 507,{ly}');T(463,ly+48,'LED',17,SYM,'middle')
    SWV(640,ly-36,72);T(630,ly+60,t('botón','button'),17,SYM,'middle')
    REED(725,ly-36,72);T(725,ly+60,t('contacto','reed'),17,SYM,'middle')
    a(f'<g transform="translate(800 {ly-13}) scale(.42)">');SPK(0,0);a('</g>');T(822,ly+48,t('bocina','speaker'),17,SYM,'middle')
    V5(950,ly+16);T(950,ly+48,'5 V',17,SYM,'middle')
    GND(1070,ly-16);T(1070,ly+48,t('tierra (GND)','ground (GND)'),17,SYM,'middle')
    NC(1210,ly);T(1210,ly+48,t('sin conectar','not connected'),17,SYM,'middle')
    dot(1345,ly);N(f'1315,{ly} 1375,{ly}');N(f'1345,{ly} 1345,{ly+22}');T(1345,ly+48,t('unión','junction'),17,SYM,'middle')
    a(f'<rect x="1440" y="{ly-25}" width="90" height="50" fill="none" stroke="#111" stroke-width="3" stroke-dasharray="10 7"/>');T(1485,ly+48,t('módulo por dentro','inside a module'),17,SYM,'middle')
    MOT(1630,ly,26);T(1630,ly+48,'motor',17,SYM,'middle')
    # cajetin
    B(1720,2230,880,220,f='#fff');P('1720,2290 2600,2290');P('1720,2370 2600,2370');P('2160,2370 2160,2450')
    T(1740,2270,'Vertex Coders LLC · Vertex-IoT-Lab',25,BLU,'start','bold')
    T(1740,2322,t('* Valor típico de este tipo de módulo. No está medido.','* Typical value for this kind of module. Not measured.'),18)
    T(1740,2352,t('Los módulos en línea continua se muestran como bloques.','Modules with a solid outline are shown as blocks.'),18)
    T(1740,2418,t('Fecha: 2026-12-30 · Rev. G','Date: 2026-12-30 · Rev. G'),20);T(2180,2418,t('Hoja 1 de 1 · Labs 1 a 16','Sheet 1 of 1 · Labs 1 to 16'),20)
    a('</g></svg>');return ''.join(s)
O='/mnt/user-data/outputs/vertex-iot-lab/docs/img/'
for L,n in(('es','esquema_electrico.es'),('en','schematic.en')):
    v=build(L).encode()
    cairosvg.svg2png(v,write_to=O+n+'.png');cairosvg.svg2pdf(v,write_to=O+n+'.pdf',scale=.45)
