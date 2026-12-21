const output = document.getElementById('output');

// Upload ZIP
document.getElementById('uploadBtn').addEventListener('click', () => {
  const fileInput = document.getElementById('codeUpload');
  const file = fileInput.files[0];
  if (!file) {
    output.textContent = 'Please select a ZIP file to upload.';
    return;
  }
  const formData = new FormData();
  formData.append('file', file);
  output.textContent = 'Uploading...';
  fetch('/api/upload', { method: 'POST', body: formData })
    .then(res => res.json())
    .then(data => {
      if (data.error) output.textContent = `Upload error: ${data.error}`;
      else output.textContent = data.message;
    })
    .catch(err => output.textContent = `Upload failed: ${err}`);
});

// Clone GitHub
document.getElementById('cloneBtn').addEventListener('click', () => {
  const query = document.getElementById('cloneQuery').value;
  const max = parseInt(document.getElementById('cloneMax').value, 10);
  output.textContent = 'Cloning...';
  fetch('/api/clone', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, max_results: max })
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) output.textContent = `Clone error: ${data.error}`;
      else output.textContent = data.output;
    })
    .catch(err => output.textContent = `Clone failed: ${err}`);
});

// Run Pipeline
document.getElementById('pipelineBtn').addEventListener('click', () => {
  const project = document.getElementById('pipelineProject').value || null;
  const kind = document.getElementById('pipelineKind').value;
  const mode = document.getElementById('pipelineMode').value;
  output.textContent = 'Running pipeline...';
  fetch('/api/pipeline', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project, kind, mode })
  })
    .then(res => res.json())
    .then(data => {
      if (data.parse_error || data.extract_error || data.uml_error) {
        output.textContent = data.parse_error || data.extract_error || data.uml_error;
      } else {
        output.textContent = `Parse:\n${data.parse}\nExtract:\n${data.extract}\nUML:\n${data.uml}`;
      }
    })
    .catch(err => output.textContent = `Pipeline error: ${err}`);
});