// ========== MULTI-STEP NAVIGATION (5 steps) ==========
let currentStep = 1;
const totalSteps = 5;
let map = null;
let marker = null;
let mapInitialized = false;

function showStep(step) {
    document.querySelectorAll('.step-panel').forEach(panel => panel.classList.remove('active'));
    const target = document.querySelector(`.step-panel[data-step="${step}"]`);
    if (target) target.classList.add('active');
    document.querySelectorAll('.progress-steps .step').forEach((el, idx) => {
        el.classList.toggle('active', idx + 1 === step);
    });
    currentStep = step;
    if (step === 3) initLocationMap();
}

function attachNavButtons() {
    document.querySelectorAll('.btn-next').forEach(btn => {
        btn.removeEventListener('click', handleNext);
        btn.addEventListener('click', handleNext);
    });
    document.querySelectorAll('.btn-prev').forEach(btn => {
        btn.removeEventListener('click', handlePrev);
        btn.addEventListener('click', handlePrev);
    });
}

function handleNext(e) {
    if (currentStep === 1) {
        if (!document.getElementById('id_category').value) return alert('Select category');
        if (!document.getElementById('id_priority').value) return alert('Select priority');
    }
    if (currentStep === 2) {
        if (!document.getElementById('id_title').value.trim()) return alert('Enter title');
        if (!document.getElementById('id_description').value.trim()) return alert('Enter description');
    }
    if (currentStep === 3) {
        if (!document.getElementById('id_location').value.trim()) return alert('Enter location or click on map');
    }
    if (currentStep === 4) {
        const include = document.getElementById('includeContact').checked;
        if (include) {
            const name = document.getElementById('submitter_name').value.trim();
            const email = document.getElementById('submitter_email').value.trim();
            if (!name || !email) return alert('Please provide name and email when contact is included');
        }
    }
    if (currentStep < totalSteps) {
        const next = currentStep + 1;
        showStep(next);
        if (next === totalSteps) updateReview();
    }
}
function handlePrev(e) { if (currentStep > 1) showStep(currentStep - 1); }

function updateReview() {
    document.getElementById('reviewCat').innerText = document.getElementById('id_category').options[document.getElementById('id_category').selectedIndex]?.text || '—';
    document.getElementById('reviewPriority').innerText = document.getElementById('id_priority').value;
    document.getElementById('reviewTitle').innerText = document.getElementById('id_title').value;
    document.getElementById('reviewDesc').innerText = document.getElementById('id_description').value;
    document.getElementById('reviewLoc').innerText = document.getElementById('id_location').value;
    const include = document.getElementById('includeContact').checked;
    document.getElementById('reviewContact').innerText = include ? 'Yes' : 'No';
    document.getElementById('reviewName').innerText = include ? document.getElementById('submitter_name').value : '—';
    document.getElementById('reviewEmail').innerText = include ? document.getElementById('submitter_email').value : '—';
    document.getElementById('reviewPhone').innerText = include ? document.getElementById('submitter_phone').value : '—';
    document.getElementById('reviewImgStatus').innerText = document.getElementById('id_attachments').files.length ? 'Attached' : 'None';
}

// ========== MAP ==========
function initLocationMap() {
    const container = document.getElementById('locationMap');
    if (!container) return;
    if (mapInitialized) { if (map) setTimeout(() => map.invalidateSize(), 100); return; }
    map = L.map('locationMap').setView([2.2492, 32.8998], 13);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
    }).addTo(map);
    map.on('click', e => {
        const lat = e.latlng.lat.toFixed(6), lng = e.latlng.lng.toFixed(6);
        const locField = document.getElementById('id_location');
        if (locField) locField.value = `Lat: ${lat}, Lng: ${lng}`;
        if (marker) map.removeLayer(marker);
        marker = L.marker(e.latlng).addTo(map);
        updateReview();
    });
    mapInitialized = true;
    const locField = document.getElementById('id_location');
    if (locField && locField.value && locField.value.startsWith('Lat:')) {
        const match = locField.value.match(/Lat:\s*([-\d.]+),\s*Lng:\s*([-\d.]+)/);
        if (match) {
            const lat = parseFloat(match[1]), lng = parseFloat(match[2]);
            const latlng = L.latLng(lat, lng);
            map.setView(latlng, 15);
            if (marker) map.removeLayer(marker);
            marker = L.marker(latlng).addTo(map);
        }
    }
    setTimeout(() => map.invalidateSize(), 200);
}
document.getElementById('useMyLocation')?.addEventListener('click', () => {
    if (!navigator.geolocation) return alert('Geolocation not supported');
    navigator.geolocation.getCurrentPosition(pos => {
        const lat = pos.coords.latitude.toFixed(6), lng = pos.coords.longitude.toFixed(6);
        const latlng = L.latLng(lat, lng);
        if (!mapInitialized) initLocationMap();
        map.setView(latlng, 15);
        document.getElementById('id_location').value = `Lat: ${lat}, Lng: ${lng}`;
        if (marker) map.removeLayer(marker);
        marker = L.marker(latlng).addTo(map);
        updateReview();
    }, () => alert('Could not get location'));
});

// ========== IMAGE PREVIEW ==========
const fileInput = document.getElementById('id_attachments');
const previewDiv = document.getElementById('preview');
if (fileInput && previewDiv) {
    fileInput.addEventListener('change', () => {
        previewDiv.innerHTML = '';
        Array.from(fileInput.files).forEach(file => {
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = ev => {
                    const img = document.createElement('img');
                    img.src = ev.target.result;
                    img.style.cssText = 'width:100px; height:100px; object-fit:cover; border-radius:8px; margin:5px;';
                    previewDiv.appendChild(img);
                };
                reader.readAsDataURL(file);
            }
        });
    });
}

// ========== FORM SUBMIT (AJAX) ==========
const form = document.getElementById('complaintForm');
if (form) {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = form.querySelector('.btn-submit');
        const original = btn.innerText;
        btn.innerText = 'Submitting...';
        btn.disabled = true;
        const formData = new FormData(form);
        try {
            const resp = await fetch('/submit/', {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            const data = await resp.json();
            if (data.success) {
                document.getElementById('refNumber').innerText = data.reference_number;
                document.getElementById('successModal').style.display = 'flex';
                form.reset();
                if (previewDiv) previewDiv.innerHTML = '';
                if (marker) map.removeLayer(marker);
                document.getElementById('id_location').value = '';
                showStep(1);
            } else {
                let err = 'Submission failed: ';
                if (data.error) err += typeof data.error === 'object' ? Object.values(data.error).flat().join(' ') : data.error;
                alert(err);
            }
        } catch (err) {
            alert('Network error. Please try again.');
        } finally {
            btn.innerText = original;
            btn.disabled = false;
        }
    });
}

// ========== INIT ==========
document.addEventListener('DOMContentLoaded', () => {
    attachNavButtons();
    showStep(1);
});

// Edit links – jump to the corresponding step
document.querySelectorAll('.edit-link').forEach(btn => {
    btn.addEventListener('click', () => {
        const targetStep = parseInt(btn.getAttribute('data-goto'));
        if (targetStep) {
            showStep(targetStep);
        }
    });
});