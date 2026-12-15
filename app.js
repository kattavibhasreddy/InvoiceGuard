const invoices = [
  {vendor:'Northstar Office Supplies', meta:'INV-2024-0917 · 17 Sep 2024', amount:'₹1,488.00', confidence:'94%', status:'High confidence', tone:'good', type:'PDF'},
  {vendor:'Greenline Groundskeeping', meta:'GL-88412 · 12 Sep 2024', amount:'₹3,240.00', confidence:'76%', status:'Check totals', tone:'warn', type:'PDF'},
  {vendor:'Marlow & Sons Electrical', meta:'MS-1093 · 09 Sep 2024', amount:'₹842.50', confidence:'61%', status:'Needs attention', tone:'risk', type:'SCAN'}
];
const list = document.querySelector('#invoiceList');
function renderInvoices(){ list.innerHTML = invoices.map((i,index)=>`<article class="invoice-card" data-index="${index}"><div class="invoice-file">${i.type}</div><div><h3>${i.vendor}</h3><p>${i.meta}</p><div class="confidence"><span class="confidence-dot ${i.tone==='good'?'':i.tone}"></span>${i.status} · ${i.confidence}</div></div><div class="amount">${i.amount}<small>Open review →</small></div></article>`).join(''); document.querySelectorAll('.invoice-card').forEach(card=>card.addEventListener('click',()=>openModal(Number(card.dataset.index)))); }
renderInvoices();
const modal=document.querySelector('#detailModal');
function openModal(index){ const i=invoices[index]; document.querySelector('#modalTitle').textContent=i.vendor; document.querySelector('.modal-subtitle').textContent=`${i.meta.split(' · ')[0]} · uploaded 2 minutes ago`; modal.classList.remove('hidden'); }
document.querySelector('#closeModal').addEventListener('click',()=>modal.classList.add('hidden'));
modal.addEventListener('click',e=>{if(e.target===modal)modal.classList.add('hidden')});
document.querySelector('#approveButton').addEventListener('click',()=>{modal.classList.add('hidden'); const toast=document.querySelector('#toast');toast.classList.remove('hidden');setTimeout(()=>toast.classList.add('hidden'),4500);});
document.querySelector('#requestInfo').addEventListener('click',()=>{modal.classList.add('hidden');showToast('Request drafted','The clerk can now contact the supplier for the missing check.');});
function showToast(title,body){const toast=document.querySelector('#toast');toast.querySelector('strong').textContent=title;toast.querySelector('small').textContent=body;toast.classList.remove('hidden');setTimeout(()=>toast.classList.add('hidden'),4500)}
document.querySelector('.close-notice').addEventListener('click',e=>e.currentTarget.parentElement.remove());
const fileInput=document.querySelector('#fileInput');
document.querySelector('#browseButton').addEventListener('click',()=>fileInput.click());
document.querySelector('#uploadTop').addEventListener('click',()=>fileInput.click());
fileInput.addEventListener('change',()=>{if(fileInput.files[0]){showToast('Invoice received',`${fileInput.files[0].name} is ready for extraction review.`);fileInput.value='';}});
const dropZone=document.querySelector('#dropZone');
['dragenter','dragover'].forEach(type=>dropZone.addEventListener(type,e=>{e.preventDefault();dropZone.style.borderColor='#3867e8';dropZone.style.background='#f7f9ff'}));
['dragleave','drop'].forEach(type=>dropZone.addEventListener(type,e=>{e.preventDefault();dropZone.style.borderColor='';dropZone.style.background=''}));
dropZone.addEventListener('drop',e=>{const file=e.dataTransfer.files[0];if(file)showToast('Invoice received',`${file.name} is ready for extraction review.`)});
document.querySelectorAll('.nav-item').forEach(item=>item.addEventListener('click',()=>{document.querySelectorAll('.nav-item').forEach(n=>n.classList.remove('active'));item.classList.add('active');document.querySelectorAll('.page').forEach(p=>p.classList.add('hidden'));document.querySelector(`#${item.dataset.view}-view`).classList.remove('hidden');}));
