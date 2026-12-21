create database DE_TH_CK_DE04
use DE_TH_CK_DE04

go 
create table OXE(
	MAO varchar(5) not null,
	TANG varchar(5),
	TOANHA varchar(5),
	DAI float,
	RONG float,
	CAO float,
	TTHAI varchar(20),
	HTSAC varchar(10),
	GIA money
)
create table KHACHHANG(
	MAKH varchar(5) not null,
	TENKH varchar(50),
	NGSINH smalldatetime,
	GIOITINH varchar(5),
	NGDK smalldatetime
)
create table XE(
	MAXE varchar(5) not null,
	BIENSO varchar(20),
	MAKH varchar(5),
	HANGXE varchar(20),
	LOAIXE varchar(20),
	TENXE varchar(20),
	DAI float,
	RONG float,
	CAO float
)

create table GUIXE(
	MAGUI varchar(5) not null,
	MAXE varchar(5),
	MAO varchar(5),
	TGBD datetime,
	TGKT datetime,
	TONGTIEN money
)

go 
insert into OXE
values
('O001', 'B1','C1', 5.2, 2, 2, 'dang bao tri', 'khong', 60),
('O002', 'B2','G1', 5.5, 2.5, 1.8, 'trong', 'co', 100),
('O003', 'B3','G2', 5.2, 2, 2, 'trong', 'khong', 60)

select * from OXE

go 
set dateformat dmy
insert into KHACHHANG
values
('KH001',' Tran Tuyet Nhi', '12/09/1999', 'Nu', '15/06/2020'),('KH002' ,'Ngo Tuan Phong', '13/09/1991', 'Nam', '17/02/2020'),('KH003' ,'Nguyen Manh Linh' , '17/05/1992', 'Nam', '18/03/2021')select * from KHACHHANGgo alter table XE alter column BIENSO varchar(20)insert into XEvalues ('X001', '14-Y3 132.25', 'KH001', 'KIA', 'dien', 'Ioniq 5', 4.635, 1.890, 1.605),('X002', '12A 111.08', 'KH002', 'BMW', 'xang', 'X3', 4.708, 1.891, 1.676),('X003', '49-T1 012.05', 'KH003', 'Toyota', 'xang', 'Cross', 4.40, 1.825, 1.62)select * from XEset dateformat dmygoalter table GUIXE add MAO varchar(5)alter table GUIXE alter column TGBD datetimealter table GUIXE alter column TGKT datetimeinsert into GUIXE values('G001', 'X001', 'O002',CONVERT(datetime,'22-02-2022 11:16:00', 29),CONVERT(datetime, '23-02-2022 11:10:00', 29), 100),('G002', 'X002', 'O003',CONVERT(datetime,'15-03-2022 12:16:00', 29), '16-03-2022 12:05:00', 60),('G003', 'X003', 'O003',CONVERT(datetime,'17-03-2022 12:16:00',29), '19-03-2022 12:16:00', 120)