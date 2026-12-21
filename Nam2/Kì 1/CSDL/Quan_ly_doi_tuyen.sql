create database Quan_ly_doi_tuyen
use Quan_ly_doi_tuyen

create table HLV(
	MAHLV varchar(10) not null,
	TENHLV varchar(50),
	QUOCTICH varchar(50),
	NGSINH smalldatetime
)


create table DOITUYEN (
	MADT varchar(10) not null, 
	MAHLV varchar(10), 
	QUOCGIA varchar(50), 
	CHAULUC varchar(20), 
	DIEM int
)

create table FINALWC (
	MAFWC varchar(10) not null, 
	NUOCTC varchar(50), 
	NAM int, 
	NGBD smalldatetime, 
	TONGKP money
)

drop table KETQUA
create table KETQUA (
	MAKQ varchar(10) not null, 
	MADT varchar(10), 
	MAFWC varchar(10), 
	TONGSOBT tinyint, 
	THUHANG int, 
	HUYCHUONG varchar(10)
)

--- insert value
set dateformat dmy
insert into HLV values
('HLV001', 'Adenor Leonardo Bacchi', 'Brazil', '25/05/1961'),
('HLV002', 'Hansi Flick', 'Duc', '24/02/1965'),
('HLV003', 'Roberto Martínez', 'Tay Ban Nha', '13/07/1973');

insert into DOITUYEN values
('DT001', 'HLV001', 'Brazil', 'Chau My', 243),
('DT002', 'HLV002', 'Duc', 'Chau Au', 222),
('DT003', 'HLV003', 'Bi', 'Chau Au', 72)

insert into FINALWC values
('WC001', 'Qatar', 2022, '20/11/2022', 13),
('WC002', 'Nga', 2018, '14/06/2018', 8),
('WC003', 'Brazil', 2014, '12/06/2014', 7);

insert into KETQUA values
('KQ001', 'DT001', 'WC001', 10, 1, 'Vang'),
('KQ002', 'DT002', 'WC001', 9, 3, 'Bac'),
('KQ003', 'DT003', 'WC001', 3, 10, NULL);

-- create constraint 
alter table HLV add constraint pk_hlv primary key (MAHLV)
alter table DOITUYEN add constraint pk_doituyen primary key (MADT)
alter table FINALWC add constraint pk_finalwc primary key (MAFWC)
alter table KETQUA add constraint pk_ketqua primary key (MAKQ)

alter table DOITUYEN add constraint fk_dt_hlv foreign key (MAHLV) references HLV(MAHLV)
alter table KETQUA add constraint fk_kq_madt foreign key (MADT) references DOITUYEN(MADT)
alter table KETQUA add constraint fk_kq_mafwc foreign key (MAFWC) references FINALWC(MAFWC)

-- cau 3
alter table KETQUA add constraint ck_ketqua check(not (HUYCHUONG != NULL or (TONGSOBT < 2 and THUHANG >5)))

-- cau 4
