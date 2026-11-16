/**
 * app.js - Women Safety Companion
 * Core Frontend Interactions: Geolocation, Web Audio Siren, SOS Trigger, Fake Call
 */

let userLocation = {
    latitude: 12.9432, // Default to BMSCE Basavanagudi
    longitude: 77.5738,
    accuracy: null,
    address: "Basavanagudi, Bengaluru (Default)"
};

let sirenAudioContext = null;
let sirenOscillator = null;
let isSirenPlaying = false;
let callTimerInterval = null;

// -----------------------------------------------------------------
// 1. Geolocation Initialization
// -----------------------------------------------------------------
function initGeolocation() {
    const locStatus = document.getElementById("locationStatusText");
    const locInput = document.getElementById("sosLocationInput");

    if (!navigator.geolocation) {
        if (locStatus) locStatus.innerHTML = "<span class='text-warning'><i class='fa-solid fa-triangle-exclamation'></i> GPS not supported. Using Basavanagudi default.</span>";
        return;
    }

    if (locStatus) {
        locStatus.innerHTML = "<span class='text-muted'><i class='fa-solid fa-spinner fa-spin'></i> Acquiring GPS coordinates...</span>";
    }

    navigator.geolocation.getCurrentPosition(
        (position) => {
            userLocation.latitude = position.coords.latitude;
            userLocation.longitude = position.coords.longitude;
            userLocation.accuracy = Math.round(position.coords.accuracy);

            const displayCoords = `Lat: ${userLocation.latitude.toFixed(4)}, Lon: ${userLocation.longitude.toFixed(4)} (±${userLocation.accuracy}m)`;
            
            if (locStatus) {
                locStatus.innerHTML = `<span class='text-success'><i class='fa-solid fa-location-crosshairs'></i> GPS Active: ${displayCoords}</span>`;
            }

            if (locInput && (!locInput.value || locInput.value.includes("Acquiring") || locInput.value.includes("Basavanagudi"))) {
                locInput.value = `GPS: ${userLocation.latitude.toFixed(5)}, ${userLocation.longitude.toFixed(5)}`;
            }

            // Fetch nearest police station preview
            loadNearestPolicePreview(userLocation.latitude, userLocation.longitude);
        },
        (error) => {
            console.warn("Geolocation warning:", error.message);
            if (locStatus) {
                locStatus.innerHTML = "<span class='text-info'><i class='fa-solid fa-map-pin'></i> Location default set to BMSCE, Basavanagudi.</span>";
            }
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 30000 }
    );
}

// -----------------------------------------------------------------
// 2. Nearest Police Preview
// -----------------------------------------------------------------
async function loadNearestPolicePreview(lat, lon) {
    const previewContainer = document.getElementById("nearestPoliceCard");
    if (!previewContainer) return;

    try {
        const response = await fetch("/api/police/nearest", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ latitude: lat, longitude: lon })
        });
        const data = await response.json();
        if (data.stations && data.stations.length > 0) {
            const st = data.stations[0];
            previewContainer.innerHTML = `
                <div class="d-flex align-items-center justify-content-between">
                    <div>
                        <h6 class="mb-1 text-primary"><i class="fa-solid fa-building-shield"></i> ${st["POLICE STATION"]}</h6>
                        <small class="text-muted d-block">${st["ADDRESS"]}</small>
                        <span class="badge bg-light text-dark border mt-1">Approx. ${st.distance_km} km away</span>
                    </div>
                    <div>
                        <a href="tel:${st['PHONE']}" class="btn btn-sm btn-outline-danger">
                            <i class="fa-solid fa-phone"></i> ${st['PHONE']}
                        </a>
                    </div>
                </div>
            `;
        }
    } catch (e) {
        console.error("Failed to load nearest police station:", e);
    }
}

// -----------------------------------------------------------------
// 3. Web Audio API Siren (Offline, No External MP3 Required)
// -----------------------------------------------------------------
function toggleSirenAlarm() {
    if (isSirenPlaying) {
        stopSirenAlarm();
    } else {
        startSirenAlarm();
    }
}

function startSirenAlarm() {
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        sirenAudioContext = new AudioCtx();

        sirenOscillator = sirenAudioContext.createOscillator();
        const gainNode = sirenAudioContext.createGain();

        sirenOscillator.type = "sawtooth";
        // Frequency sweep from 600Hz to 1200Hz back and forth
        const now = sirenAudioContext.currentTime;
        sirenOscillator.frequency.setValueAtTime(600, now);

        for (let i = 0; i < 40; i++) {
            sirenOscillator.frequency.linearRampToValueAtTime(1200, now + (i * 0.8) + 0.4);
            sirenOscillator.frequency.linearRampToValueAtTime(600, now + (i * 0.8) + 0.8);
        }

        gainNode.gain.setValueAtTime(0.7, now);
        sirenOscillator.connect(gainNode);
        gainNode.connect(sirenAudioContext.destination);

        sirenOscillator.start();
        isSirenPlaying = true;

        showSirenBanner();
        updateSirenButtons(true);
    } catch (e) {
        alert("Audio playback failed: " + e.message);
    }
}

function stopSirenAlarm() {
    if (sirenOscillator) {
        try {
            sirenOscillator.stop();
            sirenOscillator.disconnect();
        } catch (e) {}
    }
    if (sirenAudioContext) {
        try { sirenAudioContext.close(); } catch(e) {}
    }
    isSirenPlaying = false;
    hideSirenBanner();
    updateSirenButtons(false);
}

function showSirenBanner() {
    let banner = document.getElementById("activeSirenBanner");
    if (!banner) {
        banner = document.createElement("div");
        banner.id = "activeSirenBanner";
        banner.className = "siren-active-banner";
        banner.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> LOUD SIREN ALARM ACTIVE! <button class="btn btn-sm btn-light ms-2" onclick="stopSirenAlarm()">Mute</button>`;
        document.body.appendChild(banner);
    }
}

function hideSirenBanner() {
    const banner = document.getElementById("activeSirenBanner");
    if (banner) banner.remove();
}

function updateSirenButtons(active) {
    const quickBtn = document.getElementById("quickSirenBtn");
    const mainBtn = document.getElementById("mainSirenBtn");
    const label = active ? "Stop Siren" : "Siren Alarm";
    const cls = active ? "btn-danger" : "btn-outline-light";

    if (quickBtn) {
        quickBtn.innerHTML = `<i class="fa-solid fa-volume-xmark"></i> ${label}`;
        quickBtn.className = `btn btn-sm ${cls}`;
    }
    if (mainBtn) {
        mainBtn.innerHTML = active ? `<i class="fa-solid fa-volume-xmark"></i> Stop Siren` : `<i class="fa-solid fa-volume-high"></i> Sound Alarm Siren`;
        mainBtn.className = active ? `btn btn-danger` : `btn btn-outline-danger`;
    }
}

// -----------------------------------------------------------------
// 4. Fake Incoming Call Simulator (To discreetly escape danger)
// -----------------------------------------------------------------
function triggerFakeCall(callerName = "Mom") {
    const modal = document.getElementById("fakeCallModal");
    if (!modal) return;

    modal.classList.remove("d-none");
    const nameEl = modal.querySelector("h3");
    if (nameEl) nameEl.textContent = callerName;

    // Start synthesized telephone ring
    playPhoneRing();
}

let phoneRingCtx = null;
let phoneRingOsc = null;

function playPhoneRing() {
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        phoneRingCtx = new AudioCtx();
        phoneRingOsc = phoneRingCtx.createOscillator();
        const gainNode = phoneRingCtx.createGain();

        phoneRingOsc.type = "sine";
        phoneRingOsc.frequency.setValueAtTime(440, phoneRingCtx.currentTime);

        gainNode.gain.setValueAtTime(0.3, phoneRingCtx.currentTime);
        phoneRingOsc.connect(gainNode);
        gainNode.connect(phoneRingCtx.destination);
        phoneRingOsc.start();
    } catch(e) {}
}

function stopPhoneRing() {
    if (phoneRingOsc) {
        try { phoneRingOsc.stop(); } catch(e){}
    }
    if (phoneRingCtx) {
        try { phoneRingCtx.close(); } catch(e){}
    }
}

function declineFakeCall() {
    stopPhoneRing();
    clearInterval(callTimerInterval);
    const modal = document.getElementById("fakeCallModal");
    if (modal) modal.classList.add("d-none");
    const connectedDiv = document.getElementById("fakeCallConnected");
    if (connectedDiv) connectedDiv.classList.add("d-none");
}

function acceptFakeCall() {
    stopPhoneRing();
    const connectedDiv = document.getElementById("fakeCallConnected");
    if (connectedDiv) connectedDiv.classList.remove("d-none");

    let seconds = 0;
    const durationEl = document.getElementById("callDuration");
    if (callTimerInterval) clearInterval(callTimerInterval);
    callTimerInterval = setInterval(() => {
        seconds++;
        const mins = String(Math.floor(seconds / 60)).padStart(2, '0');
        const secs = String(seconds % 60).padStart(2, '0');
        if (durationEl) durationEl.textContent = `${mins}:${secs}`;
    }, 1000);
}

// -----------------------------------------------------------------
// 5. Emergency SOS Trigger Button Handler
// -----------------------------------------------------------------
async function triggerEmergencySOS() {
    const locInput = document.getElementById("sosLocationInput");
    const msgInput = document.getElementById("sosCustomMessage");
    const triggerBtn = document.getElementById("sosTriggerBtn");

    const locationText = locInput && locInput.value.trim() ? locInput.value.trim() : "Basavanagudi, Bengaluru";
    const customMessage = msgInput ? msgInput.value.trim() : "";

    // Disable button temporarily to prevent spamming
    if (triggerBtn) {
        triggerBtn.disabled = true;
        triggerBtn.innerHTML = "<i class='fa-solid fa-spinner fa-spin'></i> SENDING...";
    }

    // Get battery percentage if supported
    let batteryLevel = "Unknown";
    try {
        if (navigator.getBattery) {
            const b = await navigator.getBattery();
            batteryLevel = `${Math.round(b.level * 100)}%`;
        }
    } catch(e) {}

    try {
        const payload = {
            location_text: locationText,
            latitude: userLocation.latitude,
            longitude: userLocation.longitude,
            message: customMessage,
            battery_level: batteryLevel
        };

        const res = await fetch("/api/sos/trigger", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (data.success) {
            showSosDispatchedModal(data);
        } else {
            alert("Error triggering SOS: " + (data.error || "Unknown error"));
        }
    } catch (err) {
        alert("Failed to reach server: " + err.message);
    } finally {
        if (triggerBtn) {
            triggerBtn.disabled = false;
            triggerBtn.innerHTML = "<span class='sos-text'>SOS</span><span class='sos-sub'>PRESS FOR HELP</span>";
        }
    }
}

function showSosDispatchedModal(data) {
    // Populate modal details
    const codeEl = document.getElementById("modalSosCode");
    const timeEl = document.getElementById("modalSosTime");
    const locEl = document.getElementById("modalSosLoc");
    const textEl = document.getElementById("modalSosText");
    const waLink = document.getElementById("modalWhatsappLink");
    const smsLink = document.getElementById("modalSmsLink");

    if (codeEl) codeEl.textContent = data.sos_code;
    if (timeEl) timeEl.textContent = data.timestamp;
    if (locEl) locEl.textContent = data.location;
    if (textEl) textEl.value = data.alert_text;

    // Fast WhatsApp & SMS links
    const encodedText = encodeURIComponent(data.alert_text);
    if (waLink) waLink.href = `https://wa.me/?text=${encodedText}`;
    if (smsLink) smsLink.href = `sms:?body=${encodedText}`;

    // Show Bootstrap Modal
    const sosModalEl = document.getElementById("sosDispatchedModal");
    if (sosModalEl) {
        const modal = new bootstrap.Modal(sosModalEl);
        modal.show();
    }
}

function copyAlertText() {
    const textEl = document.getElementById("modalSosText");
    if (textEl) {
        textEl.select();
        navigator.clipboard.writeText(textEl.value);
        alert("Emergency message copied to clipboard!");
    }
}

// -----------------------------------------------------------------
// DOM Content Loaded Bindings
// -----------------------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
    initGeolocation();

    // SOS Button
    const sosBtn = document.getElementById("sosTriggerBtn");
    if (sosBtn) {
        sosBtn.addEventListener("click", triggerEmergencySOS);
    }

    // Quick Siren Buttons
    const quickSiren = document.getElementById("quickSirenBtn");
    if (quickSiren) quickSiren.addEventListener("click", toggleSirenAlarm);

    const mainSiren = document.getElementById("mainSirenBtn");
    if (mainSiren) mainSiren.addEventListener("click", toggleSirenAlarm);

    // Fake Call Buttons
    const quickFake = document.getElementById("quickFakeCallBtn");
    if (quickFake) quickFake.addEventListener("click", () => triggerFakeCall("Mom"));

    const declineBtn = document.getElementById("declineFakeCall");
    if (declineBtn) declineBtn.addEventListener("click", declineFakeCall);

    const acceptBtn = document.getElementById("acceptFakeCall");
    if (acceptBtn) acceptBtn.addEventListener("click", acceptFakeCall);
});
