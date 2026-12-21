import java.sql.*;
import java.util.ArrayList;
import java.util.List;

public class StudentDAO {
    // Thông tin kết nối SQL Server dựa trên docker chạy ở localhost
    private static final String DB_URL = "jdbc:sqlserver://localhost:1433;databaseName=QLSV;encrypt=true;trustServerCertificate=true;";
    private static final String USER = "sa";
    private static final String PASSWORD = "Password.1"; 
    
    private Connection connection;

    public void connect() throws Exception {
        Class.forName("com.microsoft.sqlserver.jdbc.SQLServerDriver");
        
        String setupUrl = "jdbc:sqlserver://localhost:1433;encrypt=true;trustServerCertificate=true;";
        try (Connection setupConn = DriverManager.getConnection(setupUrl, USER, PASSWORD);
             Statement stmt = setupConn.createStatement()) {
            String createDbSql = "IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'QLSV') " +
                                 "BEGIN " +
                                 "CREATE DATABASE QLSV " +
                                 "END";
            stmt.executeUpdate(createDbSql);
        }

        connection = DriverManager.getConnection(DB_URL, USER, PASSWORD);

        try (Statement stmt = connection.createStatement()) {
            String createTableSql = "IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[SINHVIEN]') AND type in (N'U')) " +
                    "BEGIN " +
                    "CREATE TABLE SINHVIEN (" +
                    "   MASV char(10) primary key," +
                    "   HOTEN nvarchar(40)," +
                    "   NGSINH char(10)," +
                    "   DIEMTOAN float," +
                    "   DIEMLY float," +
                    "   DIEMHOA float," +
                    "   DIEMTB float" +
                    "); " +
                    "INSERT INTO SINHVIEN values('09520001', N'Thạch Sanh', '01/01/1995', 6,4.5,7,5.8);" +
                    "INSERT INTO SINHVIEN values('09520002', N'Lý Thông', '02/03/1995', 10,10,10,10.0);" +
                    "INSERT INTO SINHVIEN values('09520003', N'Bạch Tuyết', '04/06/1996', 5,7,8,6.7);" +
                    "INSERT INTO SINHVIEN values('09520004', N'Chí Phèo', '08/04/1995', 9.5,10,9,9.5);" +
                    "INSERT INTO SINHVIEN values('09520005', N'A Phủ', '09/09/1995', 7,7,7,7.0);" +
                    "INSERT INTO SINHVIEN values('09520006', N'Xuân Tóc Đỏ', '09/10/1995', 8,8,8,8.0);" +
                    "END";
            stmt.executeUpdate(createTableSql);
        }
    }

    public List<Student> getAllStudents() throws SQLException {
        List<Student> students = new ArrayList<>();
        String sql = "SELECT * FROM SINHVIEN";
        try (Statement stmt = connection.createStatement();
             ResultSet rs = stmt.executeQuery(sql)) {
            while (rs.next()) {
                Student s = new Student(
                    rs.getString("MASV").trim(),
                    rs.getString("HOTEN"),
                    rs.getString("NGSINH"),
                    rs.getDouble("DIEMTOAN"),
                    rs.getDouble("DIEMLY"),
                    rs.getDouble("DIEMHOA")
                );
                students.add(s);
            }
        }
        return students;
    }

    public boolean mssvExists(String mssv) throws SQLException {
        String sql = "SELECT MASV FROM SINHVIEN WHERE MASV = ?";
        try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
            pstmt.setString(1, mssv);
            try (ResultSet rs = pstmt.executeQuery()) {
                return rs.next();
            }
        }
    }

    public void addStudent(Student student) throws SQLException {
        String sql = "INSERT INTO SINHVIEN(MASV, HOTEN, NGSINH, DIEMTOAN, DIEMLY, DIEMHOA, DIEMTB) VALUES(?,?,?,?,?,?,?)";
        try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
            pstmt.setString(1, student.getMssv());
            // SQL Server nvarchar cần string thông thường thông qua setString (driver sẽ tự xử lý hoặc dùng setNString)
            pstmt.setNString(2, student.getHoTen()); 
            pstmt.setString(3, student.getNgaySinh());
            pstmt.setDouble(4, student.getToan());
            pstmt.setDouble(5, student.getLy());
            pstmt.setDouble(6, student.getHoa());
            pstmt.setDouble(7, student.getDtb());
            pstmt.executeUpdate();
        }
    }

    public void updateStudent(Student student) throws SQLException {
        String sql = "UPDATE SINHVIEN SET HOTEN = ?, NGSINH = ?, DIEMTOAN = ?, DIEMLY = ?, DIEMHOA = ?, DIEMTB = ? WHERE MASV = ?";
        try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
            pstmt.setNString(1, student.getHoTen());
            pstmt.setString(2, student.getNgaySinh());
            pstmt.setDouble(3, student.getToan());
            pstmt.setDouble(4, student.getLy());
            pstmt.setDouble(5, student.getHoa());
            pstmt.setDouble(6, student.getDtb());
            pstmt.setString(7, student.getMssv());
            pstmt.executeUpdate();
        }
    }

    public void deleteStudent(String mssv) throws SQLException {
        String sql = "DELETE FROM SINHVIEN WHERE MASV = ?";
        try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
            pstmt.setString(1, mssv);
            pstmt.executeUpdate();
        }
    }

    public List<Student> searchStudent(String query) throws SQLException {
        List<Student> students = new ArrayList<>();
        String sql = "SELECT * FROM SINHVIEN WHERE MASV = ? OR HOTEN LIKE ?";
        try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
            pstmt.setString(1, query);
            pstmt.setNString(2, "%" + query + "%");
            try (ResultSet rs = pstmt.executeQuery()) {
                while (rs.next()) {
                    Student s = new Student(
                        rs.getString("MASV").trim(),
                        rs.getString("HOTEN"),
                        rs.getString("NGSINH"),
                        rs.getDouble("DIEMTOAN"),
                        rs.getDouble("DIEMLY"),
                        rs.getDouble("DIEMHOA")
                    );
                    students.add(s);
                }
            }
        }
        return students;
    }
}
