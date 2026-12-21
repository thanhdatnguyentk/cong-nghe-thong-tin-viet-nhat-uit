import javax.swing.*;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.List;

public class StudentApp extends JFrame {

    private StudentDAO dao;

    private JTextField txtMssv, txtHoTen, txtNgaySinh, txtToan, txtLy, txtHoa;
    private JButton btnOpenDB, btnAdd, btnEdit, btnDelete, btnSearch, btnThoat;
    private JTable table;
    private DefaultTableModel tableModel;

    public StudentApp() {
        setTitle("Quản lý sinh viên");
        setSize(700, 550);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        
        dao = new StudentDAO();

        initComponents();
        layoutComponents();
        addEventHandlers();

        setControlsEnabled(false);
    }

    private void initComponents() {
        txtMssv = new JTextField(15);
        txtHoTen = new JTextField(15);
        txtNgaySinh = new JTextField(15);
        txtToan = new JTextField(10);
        txtLy = new JTextField(10);
        txtHoa = new JTextField(10);

        btnOpenDB = new JButton("Mở CSDL");
        btnAdd = new JButton("Thêm");
        btnEdit = new JButton("Sửa");
        btnDelete = new JButton("Xóa");
        btnSearch = new JButton("Tìm Kiếm");
        btnThoat = new JButton("Thoát");

        String[] columns = {"MSSV", "Họ Tên", "Ngày Sinh", "Toán", "Lý", "Hóa", "ĐTB"};
        tableModel = new DefaultTableModel(columns, 0) {
            @Override
            public boolean isCellEditable(int row, int column) {
                return false; 
            }
        };
        table = new JTable(tableModel);
        table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
    }

    private void layoutComponents() {
        // Thông tin sinh viên
        JPanel infoPanel = new JPanel(new BorderLayout());
        infoPanel.setBorder(BorderFactory.createTitledBorder("Thông tin sinh viên"));
        
        JPanel gridPanel = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(10, 15, 10, 15);
        gbc.fill = GridBagConstraints.HORIZONTAL;
        
        gbc.gridx = 0; gbc.gridy = 0; gridPanel.add(new JLabel("Mã số sinh viên:"), gbc);
        gbc.gridx = 1; gbc.gridy = 0; gridPanel.add(txtMssv, gbc);
        gbc.gridx = 2; gbc.gridy = 0; gridPanel.add(new JLabel("Điểm Toán"), gbc);
        gbc.gridx = 3; gbc.gridy = 0; gridPanel.add(txtToan, gbc);
        
        gbc.gridx = 0; gbc.gridy = 1; gridPanel.add(new JLabel("Tên sinh viên:"), gbc);
        gbc.gridx = 1; gbc.gridy = 1; gridPanel.add(txtHoTen, gbc);
        gbc.gridx = 2; gbc.gridy = 1; gridPanel.add(new JLabel("Điểm Lý"), gbc);
        gbc.gridx = 3; gbc.gridy = 1; gridPanel.add(txtLy, gbc);
        
        gbc.gridx = 0; gbc.gridy = 2; gridPanel.add(new JLabel("Ngày sinh:"), gbc);
        gbc.gridx = 1; gbc.gridy = 2; gridPanel.add(txtNgaySinh, gbc);
        gbc.gridx = 2; gbc.gridy = 2; gridPanel.add(new JLabel("Điểm Hóa"), gbc);
        gbc.gridx = 3; gbc.gridy = 2; gridPanel.add(txtHoa, gbc);
        
        JPanel infoActionPanel = new JPanel(new FlowLayout(FlowLayout.RIGHT, 15, 5));
        infoActionPanel.add(btnAdd);
        infoActionPanel.add(btnEdit);
        infoActionPanel.add(btnDelete);
        
        infoPanel.add(gridPanel, BorderLayout.CENTER);
        infoPanel.add(infoActionPanel, BorderLayout.SOUTH);

        // Danh sách sinh viên
        JPanel listPanel = new JPanel(new BorderLayout());
        listPanel.setBorder(BorderFactory.createTitledBorder("Danh sách sinh viên"));
        listPanel.add(new JScrollPane(table), BorderLayout.CENTER);

        // Nút bên dưới
        JPanel bottomPanel = new JPanel(new BorderLayout());
        bottomPanel.setBorder(BorderFactory.createEmptyBorder(10, 15, 10, 15));
        JPanel leftBottom = new JPanel(new FlowLayout(FlowLayout.LEFT, 15, 0));
        leftBottom.add(btnOpenDB);
        leftBottom.add(btnSearch);
        bottomPanel.add(leftBottom, BorderLayout.WEST);
        bottomPanel.add(btnThoat, BorderLayout.EAST);

        // Tổng thể
        JPanel mainPanel = new JPanel(new BorderLayout());
        mainPanel.add(infoPanel, BorderLayout.NORTH);
        mainPanel.add(listPanel, BorderLayout.CENTER);

        add(mainPanel, BorderLayout.CENTER);
        add(bottomPanel, BorderLayout.SOUTH);
    }

    private void addEventHandlers() {
        btnOpenDB.addActionListener(new ActionListener() {
            public void actionPerformed(ActionEvent e) {
                try {
                    dao.connect();
                    loadDataToTable();
                    setControlsEnabled(true);
                    JOptionPane.showMessageDialog(StudentApp.this, "Kết nối CSDL và lấy dữ liệu thành công!");
                } catch (Exception ex) {
                    ex.printStackTrace();
                    JOptionPane.showMessageDialog(StudentApp.this, "Lỗi kết nối CSDL: " + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            }
        });

        btnThoat.addActionListener(e -> System.exit(0));

        btnAdd.addActionListener(e -> {
            if (!validateInput()) return;
            try {
                if (dao.mssvExists(txtMssv.getText().trim())) {
                    JOptionPane.showMessageDialog(this, "Mã sinh viên trùng!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                    return;
                }
                Student student = extractStudentFromFields();
                dao.addStudent(student);
                loadDataToTable();
                JOptionPane.showMessageDialog(this, "Thêm sinh viên thành công!");
                clearFields();
            } catch (Exception ex) {
                ex.printStackTrace();
                JOptionPane.showMessageDialog(this, "Lỗi thêm sinh viên: " + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
            }
        });

        btnEdit.addActionListener(e -> {
            int selectedRow = table.getSelectedRow();
            if (selectedRow == -1) {
                JOptionPane.showMessageDialog(this, "Chọn một sinh viên trong bảng để sửa!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            if (!validateInput()) return;
            try {
                Student student = extractStudentFromFields();
                dao.updateStudent(student);
                loadDataToTable();
                JOptionPane.showMessageDialog(this, "Sửa thông tin sinh viên thành công!");
            } catch (Exception ex) {
                ex.printStackTrace();
                JOptionPane.showMessageDialog(this, "Lỗi sửa sinh viên: " + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
            }
        });

        btnDelete.addActionListener(e -> {
            int selectedRow = table.getSelectedRow();
            if (selectedRow == -1) {
                JOptionPane.showMessageDialog(this, "Chọn một sinh viên trong bảng để xóa!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            String mssv = (String) tableModel.getValueAt(selectedRow, 0);
            int confirm = JOptionPane.showConfirmDialog(this, "Bạn có chắc chắn muốn xóa sinh viên MSSV: " + mssv + "?", "Xác nhận xóa", JOptionPane.YES_NO_OPTION);
            if (confirm == JOptionPane.YES_OPTION) {
                try {
                    dao.deleteStudent(mssv);
                    loadDataToTable();
                    clearFields();
                    JOptionPane.showMessageDialog(this, "Xóa sinh viên thành công!");
                } catch (Exception ex) {
                    ex.printStackTrace();
                    JOptionPane.showMessageDialog(this, "Lỗi xóa sinh viên: " + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            }
        });

        table.getSelectionModel().addListSelectionListener(e -> {
            if (!e.getValueIsAdjusting() && table.getSelectedRow() != -1) {
                int row = table.getSelectedRow();
                txtMssv.setText(tableModel.getValueAt(row, 0).toString());
                txtHoTen.setText(tableModel.getValueAt(row, 1).toString());
                txtNgaySinh.setText(tableModel.getValueAt(row, 2).toString());
                txtToan.setText(tableModel.getValueAt(row, 3).toString());
                txtLy.setText(tableModel.getValueAt(row, 4).toString());
                txtHoa.setText(tableModel.getValueAt(row, 5).toString());
                txtMssv.setEditable(false);
            } else {
                txtMssv.setEditable(true);
            }
        });

        btnSearch.addActionListener(e -> {
            String query = JOptionPane.showInputDialog(this, "Nhập Tên hoặc MSSV để tìm kiếm:");
            if (query != null && !query.trim().isEmpty()) {
                try {
                    List<Student> list = dao.searchStudent(query.trim());
                    populateTable(list);
                } catch (Exception ex) {
                    ex.printStackTrace();
                    JOptionPane.showMessageDialog(this, "Lỗi tìm kiếm: " + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            } else {
                try {
                    loadDataToTable();
                } catch (Exception ex) { }
            }
        });
    }

    private void setControlsEnabled(boolean enabled) {
        btnAdd.setEnabled(enabled);
        btnEdit.setEnabled(enabled);
        btnDelete.setEnabled(enabled);
        btnSearch.setEnabled(enabled);
    }

    private void clearFields() {
        txtMssv.setText("");
        txtHoTen.setText("");
        txtNgaySinh.setText("");
        txtToan.setText("");
        txtLy.setText("");
        txtHoa.setText("");
        table.clearSelection();
        txtMssv.setEditable(true);
    }

    private void loadDataToTable() throws Exception {
        List<Student> students = dao.getAllStudents();
        populateTable(students);
    }

    private void populateTable(List<Student> students) {
        tableModel.setRowCount(0);
        for (Student s : students) {
            tableModel.addRow(new Object[]{
                s.getMssv(), s.getHoTen(), s.getNgaySinh(),
                s.getToan(), s.getLy(), s.getHoa(), s.getDtb()
            });
        }
    }

    private boolean validateInput() {
        if (txtMssv.getText().trim().isEmpty() ||
            txtHoTen.getText().trim().isEmpty() ||
            txtNgaySinh.getText().trim().isEmpty() ||
            txtToan.getText().trim().isEmpty() ||
            txtLy.getText().trim().isEmpty() ||
            txtHoa.getText().trim().isEmpty()) {
            JOptionPane.showMessageDialog(this, "Vui lòng nhập đầy đủ thông tin!", "Lỗi", JOptionPane.ERROR_MESSAGE);
            return false;
        }

        String dob = txtNgaySinh.getText().trim();
        if (!dob.matches("\\d{2}/\\d{2}/\\d{4}")) {
            JOptionPane.showMessageDialog(this, "Ngày sinh không đúng định dạng dd/MM/yyyy!", "Lỗi", JOptionPane.ERROR_MESSAGE);
            return false;
        }

        try {
            double toan = Double.parseDouble(txtToan.getText().trim());
            double ly = Double.parseDouble(txtLy.getText().trim());
            double hoa = Double.parseDouble(txtHoa.getText().trim());
            if (toan < 0 || toan > 10 || ly < 0 || ly > 10 || hoa < 0 || hoa > 10) {
                JOptionPane.showMessageDialog(this, "Điểm phải từ 0 đến 10!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                return false;
            }
        } catch (NumberFormatException e) {
            JOptionPane.showMessageDialog(this, "Điểm phải là số!", "Lỗi", JOptionPane.ERROR_MESSAGE);
            return false;
        }

        return true;
    }

    private Student extractStudentFromFields() {
        return new Student(
            txtMssv.getText().trim(),
            txtHoTen.getText().trim(),
            txtNgaySinh.getText().trim(),
            Double.parseDouble(txtToan.getText().trim()),
            Double.parseDouble(txtLy.getText().trim()),
            Double.parseDouble(txtHoa.getText().trim())
        );
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            new StudentApp().setVisible(true);
        });
    }
}
