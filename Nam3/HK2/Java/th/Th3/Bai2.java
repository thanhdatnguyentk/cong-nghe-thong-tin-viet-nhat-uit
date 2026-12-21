import javax.swing.*;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.io.*;
import java.text.ParseException;
import java.text.SimpleDateFormat;

public class Bai2 extends JFrame {
    private JTextField txtId, txtName, txtDob;
    private JTable table;
    private DefaultTableModel model;
    private JButton btnAction, btnSave, btnEdit, btnDelete;
    private JPanel bottomMenuPanel;
    private CardLayout cardLayout;

    public static void main(String[] args) {
        try { UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName()); } catch (Exception ignored) {}
        SwingUtilities.invokeLater(() -> new Bai2().setVisible(true));
    }

    public Bai2() {
        setTitle("Quản lý sinh viên");
        setSize(700, 550);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout(5, 5));

        // ================= TOP PANEL =================
        JPanel pnlTop = new JPanel(new BorderLayout());
        pnlTop.setBorder(BorderFactory.createTitledBorder("Thông tin sinh viên"));
        
        JPanel pnlInput = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(5, 5, 5, 5); gbc.anchor = GridBagConstraints.WEST; gbc.fill = GridBagConstraints.HORIZONTAL;

        gbc.gridx = 0; gbc.gridy = 0; pnlInput.add(new JLabel("Mã số sinh viên:"), gbc);
        txtId = new JTextField(35); gbc.gridx = 1; pnlInput.add(txtId, gbc);

        gbc.gridx = 0; gbc.gridy = 1; pnlInput.add(new JLabel("Tên sinh viên:"), gbc);
        txtName = new JTextField(35); gbc.gridx = 1; pnlInput.add(txtName, gbc);

        gbc.gridx = 0; gbc.gridy = 2; pnlInput.add(new JLabel("Ngày sinh:"), gbc);
        JPanel pnlDate = new JPanel(new BorderLayout());
        txtDob = new JTextField();
        pnlDate.add(txtDob, BorderLayout.CENTER);
        pnlDate.add(new JLabel("  (dd/mm/yy)"), BorderLayout.EAST);
        gbc.gridx = 1; pnlInput.add(pnlDate, gbc);

        JPanel pnlTopBtns = new JPanel(new FlowLayout(FlowLayout.CENTER, 15, 5));
        btnAction = new JButton("Thêm");
        btnSave = new JButton("Lưu");
        btnEdit = new JButton("Sửa");
        btnDelete = new JButton("Xóa");
        pnlTopBtns.add(btnAction); pnlTopBtns.add(btnSave); pnlTopBtns.add(btnEdit); pnlTopBtns.add(btnDelete);

        pnlTop.add(pnlInput, BorderLayout.CENTER);
        pnlTop.add(pnlTopBtns, BorderLayout.SOUTH);
        add(pnlTop, BorderLayout.NORTH);

        // ================= CENTER PANEL =================
        String[] cols = {"Mã số sinh viên", "Tên sinh viên", "Ngày sinh"};
        model = new DefaultTableModel(cols, 0) {
            @Override public boolean isCellEditable(int row, int column) { return false; }
        };
        table = new JTable(model);
        table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        JScrollPane scroll = new JScrollPane(table);
        scroll.setBorder(BorderFactory.createTitledBorder("Danh sách sinh viên"));
        add(scroll, BorderLayout.CENTER);

        // ================= BOTTOM PANEL =================
        JPanel pnlBottom = new JPanel(new BorderLayout());
        pnlBottom.setBorder(BorderFactory.createEmptyBorder(5, 5, 5, 5));

        cardLayout = new CardLayout();
        bottomMenuPanel = new JPanel(cardLayout);

        // Bảng Default Menu
        JPanel pnlDef = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 0));
        JButton btnFile = new JButton("File");
        JButton btnDb = new JButton("CSDL");
        pnlDef.add(btnFile); pnlDef.add(btnDb);

        // Bảng File Menu
        JPanel pnlFile = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 0));
        JButton btnOpenFile = new JButton("Mở File");
        JButton btnSaveFile = new JButton("Lưu File");
        JButton btnCancelFile = new JButton("Hủy");
        pnlFile.add(btnOpenFile); pnlFile.add(btnSaveFile); pnlFile.add(btnCancelFile);

        bottomMenuPanel.add(pnlDef, "DEF");
        bottomMenuPanel.add(pnlFile, "FILE");

        JPanel pnlExit = new JPanel(new FlowLayout(FlowLayout.RIGHT, 10, 0));
        JButton btnExit = new JButton("Thoát");
        pnlExit.add(btnExit);

        pnlBottom.add(bottomMenuPanel, BorderLayout.WEST);
        pnlBottom.add(pnlExit, BorderLayout.EAST);
        add(pnlBottom, BorderLayout.SOUTH);

        // ================= XỬ LÝ SỰ KIỆN =================
        // Sự kiện Table: Tự động đổi nút "Thêm" -> "Hủy" khi chọn một hàng
        table.getSelectionModel().addListSelectionListener(e -> {
            if (!e.getValueIsAdjusting()) {
                int row = table.getSelectedRow();
                if (row != -1) {
                    txtId.setText(model.getValueAt(row, 0).toString());
                    txtName.setText(model.getValueAt(row, 1).toString());
                    txtDob.setText(model.getValueAt(row, 2).toString());
                    btnAction.setText("Hủy");
                } else {
                    btnAction.setText("Thêm");
                }
            }
        });

        // Nút Thêm (Hoặc Huỷ thao tác)
        btnAction.addActionListener(e -> {
            if (btnAction.getText().equals("Hủy")) {
                clearForm();
                return;
            }
            if (!validateForm()) return;
            String id = txtId.getText().trim();
            if (isDuplicateId(id, -1)) {
                JOptionPane.showMessageDialog(this, "Mã số sinh viên " + id + " này đã tồn tại. Bạn vui lòng nhập lại MSSV khác nhé!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            model.addRow(new Object[]{id, txtName.getText().trim(), txtDob.getText().trim()});
            clearForm();
        });

        // Nút Sửa
        btnEdit.addActionListener(e -> {
            int row = table.getSelectedRow();
            if (row == -1) {
                JOptionPane.showMessageDialog(this, "Bạn vui lòng chọn sinh viên trong danh sách!!!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            if (!validateForm()) return;
            String id = txtId.getText().trim();
            if (isDuplicateId(id, row)) {
                JOptionPane.showMessageDialog(this, "Mã số sinh viên " + id + " này đã tồn tại. Bạn vui lòng nhập lại MSSV khác nhé!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            model.setValueAt(id, row, 0);
            model.setValueAt(txtName.getText().trim(), row, 1);
            model.setValueAt(txtDob.getText().trim(), row, 2);
            clearForm();
        });

        btnSave.addActionListener(e -> btnEdit.doClick()); // Theo sát nút Sửa

        // Nút Xóa
        btnDelete.addActionListener(e -> {
            int row = table.getSelectedRow();
            if (row == -1) {
                JOptionPane.showMessageDialog(this, "Bạn vui lòng chọn sinh viên trong danh sách!!!", "Thông báo", JOptionPane.WARNING_MESSAGE);
                return;
            }
            String name = model.getValueAt(row, 1).toString();
            int confirm = JOptionPane.showConfirmDialog(this, "Bạn có chắc chắn muốn xóa sinh viên " + name + " không?", "Question", JOptionPane.YES_NO_OPTION, JOptionPane.QUESTION_MESSAGE);
            if (confirm == JOptionPane.YES_OPTION) {
                model.removeRow(row);
                clearForm();
            }
        });

        // Chuyển đổi Menu Thao tác File
        btnFile.addActionListener(e -> cardLayout.show(bottomMenuPanel, "FILE"));
        btnCancelFile.addActionListener(e -> cardLayout.show(bottomMenuPanel, "DEF"));
        btnExit.addActionListener(e -> System.exit(0));

        // Nút Mở File
        btnOpenFile.addActionListener(e -> {
            JFileChooser chooser = new JFileChooser();
            if (chooser.showOpenDialog(this) == JFileChooser.APPROVE_OPTION) {
                File f = chooser.getSelectedFile();
                try (BufferedReader br = new BufferedReader(new FileReader(f))) {
                    model.setRowCount(0);
                    String line;
                    while ((line = br.readLine()) != null) {
                        String[] parts = line.split(","); // Chia cắt theo dấu ,
                        if (parts.length >= 3) {
                            model.addRow(new Object[]{parts[0], parts[1], parts[2]});
                        }
                    }
                    JOptionPane.showMessageDialog(this, "Mở file " + f.getName() + " thành công!!!", "Message", JOptionPane.INFORMATION_MESSAGE);
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(this, "Lỗi khi mở file!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            }
        });

        // Nút Lưu File
        btnSaveFile.addActionListener(e -> {
            JFileChooser chooser = new JFileChooser();
            if (chooser.showSaveDialog(this) == JFileChooser.APPROVE_OPTION) {
                File f = chooser.getSelectedFile();
                if (f.exists()) {
                    int confirm = JOptionPane.showConfirmDialog(this, "File " + f.getName() + " tồn tại. Bạn có muốn ghi đè lên không?", "Thông báo", JOptionPane.YES_NO_OPTION, JOptionPane.QUESTION_MESSAGE);
                    if (confirm != JOptionPane.YES_OPTION) return;
                }
                try (BufferedWriter bw = new BufferedWriter(new FileWriter(f))) {
                    for (int i = 0; i < model.getRowCount(); i++) {
                        bw.write(model.getValueAt(i, 0) + "," + model.getValueAt(i, 1) + "," + model.getValueAt(i, 2));
                        bw.newLine();
                    }
                    JOptionPane.showMessageDialog(this, "File " + f.getName() + " đã được lưu", "Message", JOptionPane.INFORMATION_MESSAGE);
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(this, "Lỗi khi lưu file!", "Lỗi", JOptionPane.ERROR_MESSAGE);
                }
            }
        });
    }

    // ================== CÁC HÀM BỔ TRỢ ==================
    private void clearForm() {
        txtId.setText("");
        txtName.setText("");
        txtDob.setText("");
        table.clearSelection();
    }

    private boolean validateForm() {
        if (txtId.getText().trim().isEmpty() || txtName.getText().trim().isEmpty() || txtDob.getText().trim().isEmpty()) {
            JOptionPane.showMessageDialog(this, "Mã số sinh viên, tên, ngày sinh không được để trống", "Thông báo", JOptionPane.ERROR_MESSAGE);
            return false;
        }
        
        String dob = txtDob.getText().trim();
        SimpleDateFormat sdf = new SimpleDateFormat("dd/MM/yyyy");
        sdf.setLenient(false);
        try {
            if (!dob.matches("\\d{2}/\\d{2}/\\d{4}")) {
                throw new ParseException("Format", 0);
            }
            sdf.parse(dob);
        } catch (ParseException e) {
            JOptionPane.showMessageDialog(this, "Ngày sinh chưa đúng định dạng", "Thông báo", JOptionPane.ERROR_MESSAGE);
            return false;
        }
        return true;
    }

    private boolean isDuplicateId(String id, int skipRow) {
        for (int i = 0; i < model.getRowCount(); i++) {
            if (i == skipRow) continue;
            if (model.getValueAt(i, 0).toString().equals(id)) return true;
        }
        return false;
    }
}