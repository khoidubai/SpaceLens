// Translate presentation text only. Stored metadata, JSON, input values and geometry stay unchanged.
const phrases = {
  "Quan sát căn phòng trong 3D.": "Explore your room in 3D.",
  "Từ ảnh RGB đến geometry ước lượng. Xem, đối chiếu và đánh giá kết quả thực tế.": "From RGB images to estimated geometry. Inspect and compare actual reconstruction results.",
  "Đang kiểm tra GPU…": "Checking GPU…",
  "Export kết quả": "Export results",
  "Phương pháp reconstruction": "Reconstruction method",
  "Chọn bộ ảnh…": "Select an image set…",
  "Ảnh đầu vào": "Input images",
  "Chọn ảnh căn phòng": "Choose room images",
  "Ảnh RGB · tối đa 20 MiB": "RGB images · maximum 20 MiB each",
  "Upload ảnh căn phòng": "Upload room images",
  "Dùng ảnh indoor mẫu chính thức": "Use official indoor sample",
  "Chưa chọn ảnh": "No image selected",
  "Các ảnh thuộc cùng một phòng": "These images show the same room",
  "Không dùng ảnh trùng làm góc chụp mới": "Do not use duplicate images as additional viewpoints",
  "Tên test case mới": "New test case name",
  "Lưu case": "Save case",
  "Giả định camera upright": "Assume upright camera",
  "Tùy chọn chưa được xác minh bằng IMU": "Optional assumption, not verified by IMU",
  "Chọn ảnh để chạy reconstruction thực tế.": "Choose images to run real reconstruction.",
  "Ảnh RGB gốc": "Original RGB image",
  "Ảnh RGB căn phòng được chọn": "Selected room RGB image",
  "Chưa có ảnh": "No image",
  "Gần sáng · xa tối": "Near is bright · far is dark",
  "Depth map thực tế từ reconstruction model": "Actual model depth map",
  "Hiển thị sau inference": "Available after inference",
  "Ảnh upload và kết quả được lưu trên máy này. Viewer dùng tài nguyên local.": "Images and outputs stay on this computer. The viewer uses local assets.",
  "Chế độ 3D": "3D view mode",
  "Đang khởi tạo interactive viewer…": "Initializing interactive viewer…",
  "Kéo chuột: xoay": "Drag: orbit",
  "Cuộn: zoom": "Scroll: zoom",
  "Chuột phải: pan": "Right drag: pan",
  "Chưa có reconstruction": "No reconstruction yet",
  "Kết quả đo thực tế": "Measured results",
  "Model inference thực tế": "Actual model inference",
  "Lượt xử lý hiện tại": "Current processing run",
  "Điểm sau lọc": "Points after filtering",
  "Mesh đang xem": "Displayed mesh",
  "Geometry đang xem": "Displayed geometry",
  "Ứng viên mặt phẳng từ geometry nhìn thấy; nhãn bề mặt chưa được xác minh.": "Plane candidates from visible geometry. Surface labels remain unverified.",
  "Chưa có kết quả.": "No results yet.",
  "Chưa có kết quả": "No results yet",
  "Chưa xác định": "Unknown",
  "Không tự suy đoán các kích thước còn thiếu.": "Missing dimensions remain unknown.",
  "Xem room.json": "View room.json",
  "Kết quả đã chạy": "Saved reconstructions",
  "Chọn reconstruction…": "Select a reconstruction…",
  "không chạy lại inference": "without rerunning inference",
  "Chỉ số đo thực tế. Số điểm/voxel là support proxy, không phải accuracy hoặc tỷ lệ bao phủ phòng. Chưa đánh giá ground truth.": "Measured results. Point and voxel counts describe geometric support. Ground-truth accuracy and room coverage have not been evaluated.",
  "Runs thành công / thất bại": "Successful / failed runs",
  "Chưa tải.": "Not loaded.",
  "metric scale chưa calibration": "metric scale is uncalibrated",
  "không phải mô hình phòng hoàn chỉnh": "partial room representation",
  "Chọn ảnh hoặc mở một reconstruction đã chạy.": "Choose images or open a saved reconstruction.",
  "Point cloud không có faces": "Point clouds have no faces",
  "Đang tải geometry thực tế…": "Loading actual geometry…",
  "Không tải được geometry. Bạn vẫn có thể export các file kết quả.": "Could not load geometry. You can still export available files.",
  "chưa calibration": "uncalibrated",
  "Chưa phân loại": "Unclassified",
  "Camera upright là giả định chưa xác minh. Cần thêm góc chụp và reference đo để xác định kích thước.": "Upright camera is an unverified assumption. More views and measured references are needed for dimensions.",
  "Chưa có gravity/orientation: các mặt phẳng giữ nguyên trạng thái chưa phân loại. Cần thêm góc chụp và reference đo.": "Gravity and orientation are unavailable. Planes remain unclassified. More views and measured references are needed.",
  "Tất cả kết quả · ZIP": "All results · ZIP",
  "Ảnh đã chọn. Generate để chạy reconstruction thực tế.": "Image selected. Generate to run real reconstruction.",
  "Chưa có kết quả cho ảnh mới.": "No results for the new image.",
  "Chưa có reconstruction cho ảnh mới": "No reconstruction for the new image",
  "Multi-View cần 2–4 góc thật cùng phòng.": "Multi-View requires 2–4 distinct views of the same room.",
  "Sẵn sàng chạy reconstruction thực tế.": "Ready for reconstruction.",
  "Chọn tối đa 4 ảnh; mỗi ảnh tối đa 20 MiB.": "Select up to 4 images, maximum 20 MiB each.",
  "Đang upload ảnh vào máy local…": "Uploading images to this computer…",
  "Upload không thành công.": "Upload failed.",
  "Đã lưu test case; inputs và runs được quản lý riêng.": "Test case saved. Inputs and runs are stored separately.",
  "Đang chạy ": "Running ",
  " trên GPU…": " on the GPU…",
  "Hoàn tất · kết quả inference thực tế đã được lưu.": "Completed · actual inference results saved.",
  "Lượt chạy chưa hoàn tất. Xem thông báo lỗi và thử lại.": "The run did not complete. Review the error and try again.",
  "Không có kết quả mới cho lượt chạy này.": "No new result for this run.",
  "WebGL không khả dụng trong trình duyệt này.": "WebGL is unavailable in this browser.",
  "CUDA chưa sẵn sàng": "CUDA is not ready",
  "Chưa đủ CUDA/checkpoint/source để Generate. Bạn vẫn có thể xem kết quả đã chạy.": "CUDA, checkpoint or source is unavailable. You can still inspect saved outputs.",
  "Quick Scan cần 1 ảnh; Multi-View cần 2–4 ảnh riêng biệt.": "Quick Scan requires one image. Multi-View requires 2–4 distinct images.",
  "Xác nhận các ảnh Multi-View thuộc cùng một phòng.": "Confirm that the multi-view images show the same room.",
  "GPU đang xử lý một ảnh. Hãy chờ lượt chạy hiện tại hoàn tất.": "The GPU is busy. Wait for the current run to finish.",
  "Chỉ hỗ trợ JPEG hoặc PNG; chuyển HEIC sang JPEG trước khi upload.": "JPEG and PNG only. Convert HEIC before uploading.",
  "Upload tối đa 20 MiB": "Maximum upload size: 20 MiB",
  "Ảnh lỗi hoặc không đọc được": "Image is corrupt or unreadable",
  "Ảnh tối đa 50 megapixels": "Maximum image size: 50 megapixels",
  "Ảnh cần ít nhất 32 px mỗi chiều và tỷ lệ từ 1:2 đến 2:1": "Images need at least 32 pixels per side and an aspect ratio from 1:2 to 2:1",
  "Hãy chọn hoặc upload ảnh hợp lệ trước.": "Choose or upload valid images first.",
  "Input không thuộc test case đã chọn.": "Input does not belong to the selected test case.",
  "Test case cần tên và 1–4 ảnh riêng biệt.": "A test case needs a name and 1–4 distinct images.",
  "Test case chứa input không có sẵn": "The test case references unavailable inputs"
};
const ordered=Object.entries(phrases).sort((a,b)=>b[0].length-a[0].length);
let language='vi';try{language=localStorage.getItem('spacelens.language')==='en'?'en':'vi';}catch{}
const originals=new WeakMap(),attributes=new WeakMap();
export function translated(text){if(language==='vi')return text;for(const [vi,en]of ordered)text=text.split(vi).join(en);return text.replace(/(\d+) ảnh/g,(_,n)=>`${n} ${n==='1'?'image':'images'}`);}
function apply(){
 document.documentElement.lang=language;
 const button=document.getElementById('language-toggle');button.textContent=language==='vi'?'English':'Tiếng Việt';button.setAttribute('aria-label',language==='vi'?'Switch to English':'Chuyển sang Tiếng Việt');
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let node;
 while(node=walker.nextNode()){
  if(node.parentElement?.closest('script,style,pre,code,#language-toggle'))continue;
  let record=originals.get(node);if(!record||node.nodeValue!==record.written)record={source:node.nodeValue};
  const value=translated(record.source);if(node.nodeValue!==value)node.nodeValue=value;record.written=value;originals.set(node,record);
 }
 for(const element of document.querySelectorAll('[placeholder],[aria-label],[title],[alt]')){
  if(element===button)continue;let records=attributes.get(element)||{};
  for(const attr of ['placeholder','aria-label','title','alt']){const current=element.getAttribute(attr);if(current===null)continue;let record=records[attr];if(!record||current!==record.written)record={source:current};const value=translated(record.source);if(value!==current)element.setAttribute(attr,value);record.written=value;records[attr]=record;}attributes.set(element,records);
 }
}
export function initLanguage(){
 const observer=new MutationObserver(()=>{observer.disconnect();apply();watch();});
 function watch(){observer.observe(document.body,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['placeholder','aria-label','title','alt']});}
 document.getElementById('language-toggle').onclick=()=>{language=language==='vi'?'en':'vi';try{localStorage.setItem('spacelens.language',language);}catch{}observer.disconnect();apply();watch();};
 apply();watch();
}
