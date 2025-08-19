
# ICPC assist AI Agent System

Một hệ thống multi-agent (đa tác tử) tự động được thiết kế để hỗ trợ giải các bài toán lập trình thi đấu trong các kỳ thi kiểu ICPC. Hệ thống này tận dụng các Mô hình Ngôn ngữ Lớn (LLM) chạy local và một quy trình RAG (Retrieval-Augmented Generation) để phân tích đề bài, xây dựng chiến lược, sinh mã nguồn và kiểm thử giải pháp.

## 🏆 Triết lý Cốt lõi

Mục tiêu của dự án không phải là để thay thế lập trình viên, mà là để đóng vai trò một **trợ lý** siêu nhanh và giàu kiến thức. Nó tự động hóa các phần việc tốn thời gian (phân tích đề, viết code boilerplate, tìm kiếm thuật toán chuẩn) để người thi có thể tập trung vào những phần khó nhất: hiểu logic phức tạp của bài toán và gỡ lỗi các giải pháp tinh vi.

## 🛠️ Kiến trúc Hệ thống

Hệ thống hoạt động như một "dây chuyền sản xuất" gồm các Agent chuyên biệt, được quản lý bởi một "nhạc trưởng":

1.  **Orchestrator (`main.py`):** Điểm khởi đầu chính. Nó nhận đề bài thô làm đầu vào và điều phối luồng công việc giữa các Agent.

2.  **Analysis Agent (Agent Phân tích):** Phân tích văn bản thô của đề bài, trích xuất dữ liệu có cấu trúc như tiêu đề, các bài toán con (subtask), ràng buộc (constraints), và các ví dụ đầu vào/đầu ra (sample cases).

3.  **Strategy Agent (Agent Chiến lược):** "Huấn luyện viên" của đội. Với mỗi subtask, nó truy vấn cơ sở tri thức RAG để tìm ra thuật toán hoặc cấu trúc dữ liệu phù hợp nhất. Nó cũng có thể áp dụng các logic phân tích được lập trình sẵn cho các dạng bài toán quen thuộc.

4.  **Coding Agent (Agent Viết Code):** Lập trình viên chủ lực. Nó nhận chiến lược và ngữ cảnh bài toán, sau đó yêu cầu LLM sinh ra một giải pháp C++ hoàn chỉnh và có thể chạy được. Các câu lệnh (prompt) của nó được thiết kế kỹ lưỡng để dẫn dắt LLM một cách hiệu quả.

5.  **Validation Agent (Agent Kiểm thử):** "Tester" của đội. Nó tự động biên dịch mã C++ được sinh ra và chạy thử với các ví dụ được trích xuất bởi Analysis Agent, báo cáo lại các lỗi biên dịch, lỗi thực thi hoặc kết quả sai.

## 🧠 Cơ sở Tri thức (RAG)

Sức mạnh của `StrategyAgent` đến từ một cơ sở tri thức tùy chỉnh, chất lượng cao nằm trong thư mục `data/`.

-   **`data/algorithms/`**: Chứa thông tin chi tiết về các thuật toán và cấu trúc dữ liệu dưới định dạng `JSON V2.0` có cấu trúc. Mỗi file bao gồm:
    -   Tên gọi khác (aliases), danh mục (categories), và tóm tắt để cải thiện khả năng tìm kiếm.
    -   Phân tích độ phức tạp có cấu trúc.
    -   Lý thuyết chi tiết và các lỗi thường gặp.
    -   Nhiều phiên bản cài đặt bằng C++ cho các biến thể khác nhau.
    -   **Quan trọng nhất**, các bài toán ví dụ với mô tả chi tiết và thẻ (tags), cho phép "đối sánh ngữ nghĩa" giữa một bài toán mới và các dạng bài đã biết.
-   **`data/templates/`**: Lưu trữ các mẫu code C++ (boilerplate) được `CodingAgent` sử dụng.

## 🚀 Bắt đầu

### Yêu cầu
-   Python 3.9+
-   Một trình biên dịch C++ (ví dụ `g++`) đã được cài đặt và có trong PATH của hệ thống.
-   [Ollama](https://ollama.com/) đã được cài đặt và đang chạy.

### 1. Cài đặt

Sao chép repository và cài đặt các gói Python cần thiết:

```bash
git clone <đường-dẫn-repo-của-bạn>
cd ICPC_AI_Assistant
pip install -r requirements.txt
```
*(Bạn cần tạo file `requirements.txt` chứa các thư viện như `langchain`, `langchain-community`, `chromadb`, `sentence-transformers`, `ollama`,...)*

### 2. Tải về một LLM chạy Local

Hệ thống này được tối ưu cho tốc độ bằng cách sử dụng một model nhẹ, nhưng có thể được cấu hình cho các model mạnh hơn.

```bash
# Khuyến nghị cho tốc độ
ollama pull tinydolphin:1.1b

# Khuyến nghị cho kết quả chất lượng hơn (nếu bạn có đủ RAM/VRAM)
ollama pull deepseek-coder:6.7b
```

Hãy chắc chắn bạn đã cập nhật tên `model` trong file `rag_system.py` để khớp với lựa chọn của mình.

### 3. Xây dựng Cơ sở Tri thức

Trước lần chạy đầu tiên, hoặc bất cứ khi nào bạn cập nhật thư mục `data/`, bạn phải xây dựng lại kho vector:

```bash
# Lệnh này sẽ đọc tất cả các file JSON, xử lý chúng, và tạo ra thư mục `vectorstore`.
python rag_system.py
```

### 4. Chạy Hệ thống

Để giải một bài toán, hãy chạy "nhạc trưởng":

```bash
python main.py
```

Hệ thống sẽ yêu cầu bạn dán đề bài vào. Sau khi dán, gõ `---` trên một dòng mới và nhấn Enter. Các Agent sẽ bắt đầu làm việc, và các file giải pháp sẽ được tạo ra trong thư mục gốc.

---

## 🚧 Các Vấn đề Hiện tại & Lộ trình Phát triển

Dự án này đang trong giai đoạn phát triển. Dưới đây là các vấn đề đã biết và các lĩnh vực cần cải thiện trong tương lai. Mọi sự đóng góp đều được hoan nghênh!

### 📌 Vấn đề đã biết (Cần sửa trong ngắn hạn)

1.  **Chất lượng Code thấp từ các LLM nhỏ:**
    -   **Vấn đề:** Model `tinydolphin:1.1b` hiện tại rất nhanh nhưng thường sinh ra code sai cú pháp, không hoàn chỉnh, hoặc sai logic, đặc biệt với các bài toán không khớp hoàn toàn với một mẫu nào trong cơ sở tri thức.
    -   **Giải pháp đề xuất:** Triển khai một vòng lặp "Sửa lỗi Code". Nếu `ValidationAgent` báo lỗi, hãy đưa thông báo lỗi và đoạn code hỏng ngược lại cho `CodingAgent` với một prompt kiểu: `"Đoạn code này đã thất bại với lỗi sau: [lỗi]. Hãy sửa nó."`

2.  **Regex của `AnalysisAgent` quá cứng nhắc:**
    -   **Vấn đề:** Regex để trích xuất ví dụ có thể thất bại nếu đề bài sử dụng định dạng lạ (ví dụ: "Testcase 1", "Input:", "Output:").
    -   **Giải pháp đề xuất:** Phát triển một chiến lược phân tích đa tầng, mạnh mẽ hơn. Đầu tiên, chia văn bản thành các khối logic (Đề bài, Input, Output, Ghi chú,...). Sau đó, áp dụng regex trong từng khối cụ thể để tăng độ chính xác.

3.  **`StrategyAgent` phụ thuộc vào Từ khóa:**
    -   **Vấn đề:** Logic phân tích đặc biệt cho bài "Lever" hiện tại dựa trên một từ khóa đơn giản trong tiêu đề. Điều này không thể mở rộng.
    -   **Giải pháp đề xuất:** Tạo một "Agent Phân loại Bài toán" chạy trước `StrategyAgent`. Agent này có thể là một hệ thống dựa trên luật hoặc một model nhỏ được tinh chỉnh để gán thẻ cho bài toán (ví dụ: `["graph", "shortest_path"]`, `["dp", "knapsack"]`) dựa trên nội dung, từ đó cung cấp đầu vào tốt hơn cho truy vấn RAG.

### 🌱 Lộ trình Phát triển (Tầm nhìn Dài hạn)

1.  **Đội Agent có Phân cấp:**
    -   **Tầm nhìn:** Thay vì một dây chuyền tuyến tính, tạo ra một cấu trúc agent quản lý-nhân viên. Một "Agent Trưởng" sẽ phân tích bài toán và giao nhiệm vụ cho các agent chuyên biệt. Với một bài đồ thị, nó có thể gọi một `GraphTheoryAgent`; với bài hình học, một `GeometryAgent`. Điều này cho phép chuyên môn hóa sâu hơn nhiều.

2.  **Tự động Mở rộng Cơ sở Tri thức:**
    -   **Tầm nhìn:** Tạo một agent có khả năng duyệt các trang thi đấu như Codeforces và AtCoder. Khi nó tìm thấy một bài toán mới và "editorial" (bài giải thích chính thức), nó có thể tự động phân tích bài giải và các lời giải được chấp nhận để tạo ra một file kiến thức `.json` mới và thêm vào `data/algorithms`. Điều này sẽ giúp hệ thống tự cải thiện theo thời gian.

3.  **Agent Gỡ lỗi Tương tác:**
    -   **Tầm nhìn:** Khi một giải pháp thất bại trên một test case tùy chỉnh do người dùng cung cấp, một `InteractiveDebuggerAgent` sẽ được kích hoạt. Nó sẽ đặt các câu hỏi làm rõ cho người dùng, đề xuất vị trí đặt các câu lệnh in (`cout`), và phân tích output để giúp xác định lỗ hổng logic, mô phỏng một buổi gỡ lỗi lập trình đôi.

4.  **Tinh chỉnh (Fine-Tuning) một Model Chuyên biệt:**
    -   **Tầm nhìn:** Mục tiêu cuối cùng. Thu thập một bộ dữ liệu lớn gồm các cặp (đề bài, giải pháp C++) từ các nền tảng lập trình thi đấu. Sử dụng bộ dữ liệu này để tinh chỉnh một LLM mã nguồn mở cỡ nhỏ đến vừa (ví dụ model 3B hoặc 7B tham số). Một model được tinh chỉnh chuyên biệt sẽ hiểu các sắc thái của lập trình thi đấu tốt hơn bất kỳ model đa dụng nào, dẫn đến một bước nhảy vọt về chất lượng code và chiều sâu chiến lược.