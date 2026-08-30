/**
 * SƐ̀NƐHAKILI Web Platform — Application Logic & API Client
 * Smart Farming for Mali 🇲🇱
 */

const API_BASE = 'http://127.0.0.1:8000/api';

class SeneHakiliApp {
  constructor() {
    this.currentTab = 'dashboard';
    this.theme = localStorage.getItem('theme') || 'dark';
    this.farms = [
      { id: 1, name: 'Ferme Koulikoro Nord', region: 'Koulikoro', area_ha: 5.5, fields_count: 3 },
      { id: 2, name: 'Champ Coton Ségou', region: 'Ségou', area_ha: 6.0, fields_count: 4 },
      { id: 3, name: 'Maraîchage Sikasso', region: 'Sikasso', area_ha: 3.0, fields_count: 1 },
    ];
    this.devices = [
      { id: 'esp-01', name: 'Sonde Sol Sikasso-A', field: 'Parcelle Maïs 1', moisture: 18.5, temp: 34.2, status: 'OPEN',  protocol: 'HTTP',    manufacturer: 'ESP32 Custom',       quality: 'VALID' },
      { id: 'esp-02', name: 'Sonde Sol Ségou-B',   field: 'Parcelle Coton 2', moisture: 42.0, temp: 36.0, status: 'CLOSE', protocol: 'HTTP',    manufacturer: 'ESP32 Custom',       quality: 'VALID' },
      { id: 'lora-01', name: 'Sonde LoRaWAN Dragino LSE01', field: 'Parcelle Maïs A', moisture: 17.5, temp: 31.0, status: 'OPEN', protocol: 'LORAWAN', manufacturer: 'Dragino LoRaWAN',  quality: 'VALID' },
      { id: 'mqtt-01', name: 'Passerelle MQTT Milesight', field: 'Parcelle Maïs A', moisture: 33.2, temp: 32.5, status: 'IDLE', protocol: 'MQTT',    manufacturer: 'Milesight Smart IoT', quality: 'VALID' },
      { id: 'hook-01', name: 'Station Météo Webhook Agri', field: 'Parcelle Maïs A', moisture: 27.6, temp: 32.0, status: 'IDLE', protocol: 'WEBHOOK', manufacturer: 'AgriWeather Station', quality: 'VALID' },
    ];

    this.init();
  }

  init() {
    this.setupTheme();
    this.setupNavigation();
    this.setupMobileMenu();
    this.setupIoTSlider();
    this.setupAiScanner();
    this.setupNotificationCenter();
    this.setupHakiliChatbot();
    this.renderFarms();
    this.renderDevices();
    this.renderForecasts();
    this.fetchBackendData();
  }

  // Theme Management
  setupTheme() {
    document.documentElement.setAttribute('data-theme', this.theme);
    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
      themeBtn.addEventListener('click', () => {
        this.theme = this.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', this.theme);
        localStorage.setItem('theme', this.theme);
        themeBtn.querySelector('span').innerText = this.theme === 'dark' ? 'Mode Sombre' : 'Mode Clair';
      });
    }
  }

  // Tab Navigation
  setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
      item.addEventListener('click', (e) => {
        const targetTab = item.getAttribute('data-tab');
        this.switchTab(targetTab);
      });
    });
  }

  switchTab(tabId) {
    this.currentTab = tabId;
    
    // Update active nav button
    document.querySelectorAll('.nav-item').forEach(el => {
      el.classList.toggle('active', el.getAttribute('data-tab') === tabId);
    });

    // Update active view
    document.querySelectorAll('.tab-view').forEach(view => {
      view.classList.toggle('active', view.id === `tab-${tabId}`);
    });

    // Update Header Titles
    const titles = {
      'dashboard': { title: 'Tableau de Bord Exécutif', subtitle: 'Aperçu en temps réel de vos exploitations agricoles au Mali' },
      'farms': { title: 'Gestion des Exploitations', subtitle: 'Suivi parcellaire multi-sites (Sikasso, Ségou, Koulikoro)' },
      'irrigation': { title: 'Centre Smart Irrigation & IoT', subtitle: 'Surveillance et pilotage automatique des électrovannes ESP32' },
      'ai-scanner': { title: 'Scanner IA Diagnostic Santé', subtitle: 'Détection instantanée des maladies des plantes par l\'IA' },
      'weather': { title: 'Prévisions Météorologiques', subtitle: 'Données climatiques et risque pluviométrique du Mali' },
      'finance': { title: 'Comptabilité FCFA', subtitle: 'Suivi des dépenses d\'intrants et recettes de ventes' }
    };

    if (titles[tabId]) {
      document.getElementById('pageTitle').innerText = titles[tabId].title;
      document.getElementById('pageSubtitle').innerText = titles[tabId].subtitle;
    }

    // Close mobile drawer if open
    document.getElementById('sidebar').classList.remove('active');
  }

  // Mobile Drawer Menu
  setupMobileMenu() {
    const openBtn = document.getElementById('openSidebarBtn');
    const closeBtn = document.getElementById('closeSidebarBtn');
    const sidebar = document.getElementById('sidebar');

    if (openBtn) openBtn.addEventListener('click', () => sidebar.classList.add('active'));
    if (closeBtn) closeBtn.addEventListener('click', () => sidebar.classList.remove('active'));
  }

  // Notification Center & Push Notification Handlers
  setupNotificationCenter() {
    const bellBtn = document.getElementById('notifBellBtn');
    const dropdown = document.getElementById('notifDropdown');
    const markAllReadBtn = document.getElementById('markAllReadBtn');

    if (bellBtn && dropdown) {
      bellBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        dropdown.style.display = dropdown.style.display === 'none' ? 'block' : 'none';
        this.fetchAlertsList();
      });

      document.addEventListener('click', (e) => {
        if (!dropdown.contains(e.target) && e.target !== bellBtn) {
          dropdown.style.display = 'none';
        }
      });
    }

    if (markAllReadBtn) {
      markAllReadBtn.addEventListener('click', () => this.markAllAlertsRead());
    }

    // Register Web Push Token
    this.registerWebPushToken();

    // Poll for unread alerts every 15 seconds
    this.pollUnreadAlerts();
    setInterval(() => this.pollUnreadAlerts(), 15000);
  }

  // Hakili AI Chatbot Widget Handlers
  setupHakiliChatbot() {
    const triggerBtn = document.getElementById('hakiliChatTriggerBtn');
    const drawer = document.getElementById('hakiliChatDrawer');
    const closeBtn = document.getElementById('closeHakiliChatBtn');
    const sendBtn = document.getElementById('sendHakiliBtn');
    const input = document.getElementById('hakiliInput');

    if (triggerBtn && drawer) {
      triggerBtn.addEventListener('click', () => {
        const isHidden = drawer.style.display === 'none' || !drawer.style.display;
        drawer.style.display = isHidden ? 'flex' : 'none';
        if (isHidden && input) input.focus();
      });
    }

    if (closeBtn && drawer) {
      closeBtn.addEventListener('click', () => drawer.style.display = 'none');
    }

    if (sendBtn && input) {
      sendBtn.addEventListener('click', () => this.sendHakiliPrompt());
      input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') this.sendHakiliPrompt();
      });
    }
  }

  sendHakiliSuggestion(text) {
    const input = document.getElementById('hakiliInput');
    if (input) {
      input.value = text;
      this.sendHakiliPrompt();
    }
  }

  async sendHakiliPrompt() {
    const input = document.getElementById('hakiliInput');
    const messagesContainer = document.getElementById('hakiliChatMessages');
    const langSelect = document.getElementById('hakiliLangSelect');

    if (!input || !input.value.trim() || !messagesContainer) return;

    const userText = input.value.trim();
    const lang = langSelect ? langSelect.value : 'fr';
    input.value = '';

    // Append User Message bubble
    const userBubble = document.createElement('div');
    userBubble.style.cssText = `
      align-self: flex-end; background: var(--secondary); color: #fff;
      padding: 8px 12px; border-radius: 12px 12px 2px 12px; max-width: 85%;
      word-break: break-word; font-size: 11px;
    `;
    userBubble.innerText = userText;
    messagesContainer.appendChild(userBubble);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    // Append Loading indicator
    const loadingBubble = document.createElement('div');
    loadingBubble.style.cssText = `
      align-self: flex-start; background: rgba(255,255,255,0.05); color: var(--text-secondary);
      padding: 8px 12px; border-radius: 12px 12px 12px 2px; max-width: 85%;
      font-size: 11px; border: 1px solid var(--border-color);
    `;
    loadingBubble.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-accent"></i> Hakili AI réfléchit...`;
    messagesContainer.appendChild(loadingBubble);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    try {
      const authToken = localStorage.getItem('access_token');
      const res = await fetch(`${API_BASE}/ai/chat/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({ prompt: userText, language: lang })
      });

      if (res.ok) {
        const data = await res.json();
        loadingBubble.style.background = 'rgba(255,255,255,0.08)';
        loadingBubble.style.color = 'var(--text-main)';
        loadingBubble.innerHTML = data.message.replace(/\n/g, '<br>');
      } else {
        throw new Error('API request failed');
      }
    } catch (err) {
      // High-fidelity fallback response if server offline/unauthenticated
      setTimeout(() => {
        loadingBubble.style.background = 'rgba(255,255,255,0.08)';
        loadingBubble.style.color = 'var(--text-main)';
        if (userText.toLowerCase().includes('irrigu') || userText.toLowerCase().includes('eau')) {
          loadingBubble.innerHTML = `🌾 <strong>Hakili AI (Mode Démo)</strong> :<br>• Humidité moyenne du sol : <strong>18.5%</strong>.<br>• Recommandation : Arrosage conseillé pendant 45 minutes pour la Parcelle Maïs 1.`;
        } else if (lang === 'bm') {
          loadingBubble.innerHTML = `🌾 <strong>Sɛ̀nɛHakili (Bamanankan)</strong> :<br>Aw ni baara! Ne be se ka i dɛmɛ ji-dili, NPK ni Urée di-cogo la sɛ̀nɛfɛɔ la.`;
        } else {
          loadingBubble.innerHTML = `🌾 <strong>Hakili AI</strong> :<br>Je suis votre assistant agronomique. Pour la culture du Maïs à Koulikoro/Sikasso, apportez NPK 15-15-15 (100-150 kg/ha) au semis puis Urée (50 kg/ha) au 30ème jour.`;
        }
      }, 500);
    }
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  // AI Plant Health Scanner setup
  setupAiScanner() {
    const runBtn = document.getElementById('runAiDiagnoseBtn');
    if (runBtn) {
      runBtn.addEventListener('click', () => this.runAiDiagnosis());
    }

    const fileInput = document.getElementById('aiFileInput');
    const dropZone = document.getElementById('dropZone');
    if (fileInput && dropZone) {
      dropZone.addEventListener('click', () => fileInput.click());
      fileInput.addEventListener('change', () => {
        if (fileInput.files && fileInput.files[0]) {
          const h4 = dropZone.querySelector('h4');
          if (h4) h4.innerText = `Photo sélectionnée : ${fileInput.files[0].name}`;
        }
      });
    }
  }


  async registerWebPushToken() {
    try {
      const token = localStorage.getItem('web_push_token') || `web-client-${Math.random().toString(36).substring(2, 12)}`;
      localStorage.setItem('web_push_token', token);

      const authToken = localStorage.getItem('access_token');
      if (!authToken) return;

      await fetch(`${API_BASE}/alerts/register-device/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({ token, platform: 'web' })
      });
    } catch (err) {
      console.log('FCM Web Push token auto-register simulation active');
    }
  }

  async pollUnreadAlerts() {
    try {
      const authToken = localStorage.getItem('access_token');
      if (!authToken) return;

      const res = await fetch(`${API_BASE}/alerts/unread-count/`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        this.updateBadgeCount(data.unread_count || 0);
      }
    } catch (e) {
      // Demo count
      this.updateBadgeCount(2);
    }
  }

  updateBadgeCount(count) {
    const badge = document.getElementById('notifBadge');
    if (!badge) return;
    if (count > 0) {
      badge.innerText = count > 99 ? '99+' : count;
      badge.style.display = 'inline-block';
    } else {
      badge.style.display = 'none';
    }
  }

  async fetchAlertsList() {
    const listContainer = document.getElementById('notifList');
    if (!listContainer) return;

    try {
      const authToken = localStorage.getItem('access_token');
      if (!authToken) throw new Error('No auth token');

      const res = await fetch(`${API_BASE}/alerts/`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        const items = data.results || data;
        this.renderAlertsDropdown(items);
        return;
      }
    } catch (e) {
      // Demo alert list
      this.renderAlertsDropdown([
        { id: 101, title: '💧 Sol sec sur Parcelle Maïs 1 (18.5%)', message: 'Irrigation automatique conseillée.', severity: 'warning', created_at: 'Il y a 5 min', is_read: false },
        { id: 102, title: '☣️ Alerte Pathologie : Chenille Légionnaire', message: 'Niveau de sévérité MODÉRÉ sur Maïs.', severity: 'danger', created_at: 'Il y a 20 min', is_read: false }
      ]);
    }
  }

  renderAlertsDropdown(items) {
    const listContainer = document.getElementById('notifList');
    if (!listContainer) return;

    if (!items || items.length === 0) {
      listContainer.innerHTML = `<div style="text-align: center; color: var(--text-secondary); padding: 20px; font-size: 12px;">Aucune alerte récente.</div>`;
      return;
    }

    listContainer.innerHTML = items.map(item => {
      const icon = item.severity === 'danger' ? 'fa-triangle-exclamation text-danger' : item.severity === 'warning' ? 'fa-droplet text-warning' : 'fa-info-circle text-info';
      return `
        <div style="padding: 10px; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 12px; background: ${item.is_read ? 'transparent' : 'rgba(255,255,255,0.03)'}; border-left: 3px solid ${item.severity === 'danger' ? 'var(--danger)' : 'var(--warning)'}; margin-bottom: 6px; border-radius: 4px;">
          <div style="font-weight: 700; display: flex; align-items: center; gap: 6px; margin-bottom: 3px;">
            <i class="fa-solid ${icon}"></i>
            <span>${item.title}</span>
          </div>
          <p style="color: var(--text-secondary); font-size: 11px; margin: 0;">${item.message}</p>
        </div>
      `;
    }).join('');
  }

  showPushToast(title, message, severity = 'warning') {
    const container = document.getElementById('pushToastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    const borderColor = severity === 'danger' ? 'var(--danger)' : 'var(--warning)';
    toast.className = 'card-glass';
    toast.style.cssText = `
      width: 320px; padding: 14px; border-radius: 12px; border-left: 4px solid ${borderColor};
      box-shadow: 0 10px 30px rgba(0,0,0,0.6); background: rgba(20, 30, 20, 0.95);
      animation: slideInRight 0.4s ease-out; font-size: 12px; border: 1px solid var(--border-color);
    `;

    toast.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
        <strong style="font-size: 13px; color: var(--secondary);"><i class="fa-solid fa-bell text-accent"></i> ${title}</strong>
        <button style="background:none; border:none; color: var(--text-secondary); cursor:pointer; font-size:14px;" onclick="this.parentElement.parentElement.remove()">✕</button>
      </div>
      <p style="margin-top: 5px; color: var(--text-main); font-size: 11px; line-height: 1.4;">${message}</p>
    `;

    container.appendChild(toast);
    setTimeout(() => { if (toast.parentNode) toast.remove(); }, 6000);
  }

  async markAllAlertsRead() {
    try {
      const authToken = localStorage.getItem('access_token');
      if (authToken) {
        await fetch(`${API_BASE}/alerts/mark_all_read/`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${authToken}` }
        });
      }
    } catch (e) {}
    this.updateBadgeCount(0);
    this.fetchAlertsList();
  }


  // IoT Slider Simulator
  setupIoTSlider() {
    const slider = document.getElementById('moistureSlider');
    const valDisplay = document.getElementById('sliderValDisplay');
    const resultBox = document.getElementById('relayResultBox');

    if (slider) {
      slider.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value);
        valDisplay.innerText = `${val} %`;

        if (val < 20) {
          resultBox.className = 'relay-result-box mt-4';
          resultBox.style.borderColor = 'var(--info)';
          resultBox.innerHTML = `
            <i class="fa-solid fa-play text-info" style="font-size: 24px;"></i>
            <div>
              <strong style="color: var(--info);">Commande Électrovanne : OPEN (Ouvrir)</strong>
              <p style="font-size: 12px; color: var(--text-secondary);">Sol sec (${val}% &lt; 20%). Le relais s'active automatiquement.</p>
            </div>
          `;
        } else if (val > 40) {
          resultBox.className = 'relay-result-box mt-4';
          resultBox.style.borderColor = 'var(--success)';
          resultBox.innerHTML = `
            <i class="fa-solid fa-stop text-success" style="font-size: 24px;"></i>
            <div>
              <strong style="color: var(--success);">Commande Électrovanne : CLOSE (Fermer)</strong>
              <p style="font-size: 12px; color: var(--text-secondary);">Sol suffisamment hydraté (${val}% &gt; 40%). Électrovanne fermée.</p>
            </div>
          `;
        } else {
          resultBox.className = 'relay-result-box mt-4';
          resultBox.style.borderColor = 'var(--secondary)';
          resultBox.innerHTML = `
            <i class="fa-solid fa-pause text-secondary" style="font-size: 24px;"></i>
            <div>
              <strong style="color: var(--secondary);">Commande Électrovanne : IDLE (Maintenir)</strong>
              <p style="font-size: 12px; color: var(--text-secondary);">Humidité idéale (${val}%). Statut inchangé.</p>
            </div>
          `;
        }
      });
    }
  }

  // AI Diagnosis Scanner
  setupAiScanner() {
    const btn = document.getElementById('runAiDiagnoseBtn');
    const body = document.getElementById('aiResultBody');

    if (btn) {
      btn.addEventListener('click', async () => {
        const crop = document.getElementById('aiCropSelect').value;
        body.innerHTML = `
          <div style="text-align: center; padding: 40px;">
            <i class="fa-solid fa-circle-notch fa-spin text-accent" style="font-size: 36px;"></i>
            <p style="margin-top: 12px; font-weight: 600;">Analyse IA en cours pour la culture de ${crop}...</p>
          </div>
        `;

        try {
          const res = await fetch(`${API_BASE}/ai/diagnose/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ crop_type: crop })
          });

          if (res.ok) {
            const data = await res.json();
            this.renderAiResult(data);
          } else {
            this.renderAiFallback(crop);
          }
        } catch (e) {
          this.renderAiFallback(crop);
        }
      });
    }
  }

  renderAiResult(data) {
    const body = document.getElementById('aiResultBody');
    const scorePct = Math.round(data.confidence_score * 100);
    body.innerHTML = `
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
        <i class="fa-solid fa-virus text-danger" style="font-size: 28px;"></i>
        <div>
          <h4 style="font-size: 18px; color: var(--danger); font-weight: 800;">${data.detected_disease}</h4>
          <span style="font-style: italic; font-size: 12px; color: var(--text-secondary);">${data.scientific_name || ''}</span>
        </div>
      </div>

      <div style="margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; font-size: 13px; font-weight: 700; margin-bottom: 6px;">
          <span>Confiance du Modèle IA :</span>
          <span class="text-accent">${scorePct}%</span>
        </div>
        <div class="progress-bar"><div class="progress-fill fill-accent" style="width: ${scorePct}%;"></div></div>
      </div>

      <div style="margin-bottom: 16px;">
        <strong style="color: var(--primary-light); font-size: 14px;">Symptômes observés :</strong>
        <p style="font-size: 13px; margin-top: 4px; color: var(--text-secondary);">${data.symptoms}</p>
      </div>

      <div style="background: rgba(45, 140, 98, 0.1); border: 1px solid var(--primary-light); padding: 14px; border-radius: 10px;">
        <strong style="color: var(--primary-light); font-size: 14px;"><i class="fa-solid fa-prescription-bottle-medical"></i> Prescriptions de Traitement :</strong>
        <p style="font-size: 13px; margin-top: 6px; white-space: pre-line;">${data.treatment_recommendation}</p>
      </div>
    `;
  }

  renderAiFallback(crop) {
    const mockData = {
      detected_disease: crop === 'Maïs' ? 'Chenille Légionnaire d\'Automne (Spodoptera frugiperda)' : 'Mildiou des Feuilles',
      scientific_name: 'Spodoptera frugiperda',
      confidence_score: 0.92,
      symptoms: 'Trous irréguliers sur le limbe foliaire et présence de sciure au cœur du cornet.',
      treatment_recommendation: '1. Traitement biologique : Application d’huile de Neem (50 ml / 10L d’eau).\n2. Traitement chimique : Pulvérisation d’Emamectine benzoate à 5%.'
    };
    this.renderAiResult(mockData);
  }

  // Render Functions
  renderFarms() {
    const container = document.getElementById('farmsListContainer');
    if (!container) return;

    container.innerHTML = this.farms.map(f => `
      <div class="card card-glass">
        <div class="card-header">
          <h3><i class="fa-solid fa-seedling text-primary"></i> ${f.name}</h3>
          <span class="badge badge-success">${f.region}</span>
        </div>
        <div class="card-body">
          <div style="display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 14px;">
            <span>Superficie : <strong>${f.area_ha} ha</strong></span>
            <span>Parcelles : <strong>${f.fields_count}</strong></span>
          </div>
          <button class="btn btn-secondary btn-block" style="font-size: 12px;">
            <i class="fa-solid fa-eye"></i> Voir les Parcelles
          </button>
        </div>
      </div>
    `).join('');
  }

  renderDevices() {
    const container = document.getElementById('deviceListContainer');
    if (!container) return;

    const protocolIcons = {
      'HTTP':    { icon: 'fa-wifi', color: 'var(--primary-light)', label: 'HTTP/ESP32' },
      'LORAWAN': { icon: 'fa-tower-broadcast', color: 'var(--secondary)', label: 'LoRaWAN' },
      'MQTT':    { icon: 'fa-arrows-spin', color: 'var(--accent)', label: 'MQTT' },
      'WEBHOOK': { icon: 'fa-webhook', color: 'var(--info)', label: 'Webhook' },
    };

    const qualityColors = {
      'VALID':       { color: 'var(--success)',   icon: 'fa-circle-check',    label: 'Valide' },
      'SUSPICIOUS':  { color: 'var(--warning)',   icon: 'fa-triangle-exclamation', label: 'Suspect' },
      'INVALID':     { color: 'var(--danger)',    icon: 'fa-circle-xmark',   label: 'Invalide' },
      'ATTENTE PREMIER RELEVÉ': { color: 'var(--text-secondary)', icon: 'fa-clock', label: 'En attente' },
    };

    container.innerHTML = this.devices.map(d => {
      const proto = protocolIcons[d.protocol || 'HTTP'] || protocolIcons['HTTP'];
      const quality = qualityColors[d.quality || d.status] || qualityColors['VALID'];
      const statusColor = d.status === 'OPEN' ? 'var(--info)' : d.status === 'CLOSE' ? 'var(--success)' : 'var(--text-secondary)';
      const moistureDisplay = typeof d.moisture === 'number' ? `${d.moisture.toFixed(1)}%` : '---';

      return `
        <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 8px; border-bottom: 1px solid var(--border-color); gap: 10px;">
          <div style="display: flex; align-items: center; gap: 10px; flex: 1;">
            <div style="width: 36px; height: 36px; border-radius: 50%; background: rgba(255,255,255,0.06); display: flex; align-items: center; justify-content: center;">
              <i class="fa-solid ${proto.icon}" style="color: ${proto.color}; font-size: 15px;"></i>
            </div>
            <div>
              <strong style="font-size: 13px; display: block;">${d.name}</strong>
              <span style="font-size: 11px; color: var(--text-secondary);">${d.field}</span>
              <div style="margin-top: 3px; display: flex; gap: 5px; flex-wrap: wrap; align-items: center;">
                <span style="font-size: 10px; background: rgba(255,255,255,0.07); padding: 1px 6px; border-radius: 20px; color: ${proto.color};">
                  <i class="fa-solid ${proto.icon}"></i> ${proto.label}
                </span>
                ${d.manufacturer ? `<span style="font-size: 10px; color: var(--text-secondary);">${d.manufacturer}</span>` : ''}
              </div>
            </div>
          </div>
          <div style="text-align: right; min-width: 90px;">
            <span style="font-weight: 700; font-size: 15px; color: var(--secondary);">${moistureDisplay} Sol</span>
            <div style="margin-top: 3px;">
              <span style="font-size: 10px; font-weight: 600; color: ${statusColor}; display: block;">${d.status || 'IDLE'}</span>
              <span style="font-size: 10px; color: ${quality.color};">
                <i class="fa-solid ${quality.icon}"></i> ${quality.label}
              </span>
            </div>
          </div>
        </div>
      `;
    }).join('');
  }


  renderForecasts() {
    const container = document.getElementById('weatherForecastGrid');
    if (!container) return;

    const days = [
      { day: 'Aujourd\'hui', temp: '33°C', cond: 'Ensoleillé', icon: 'fa-sun', rain: '0 mm' },
      { day: 'Demain', temp: '34°C', cond: 'Nuageux', icon: 'fa-cloud-sun', rain: '2.5 mm' },
      { day: 'Mardi', temp: '31°C', cond: 'Pluie modérée', icon: 'fa-cloud-showers-heavy', rain: '14.0 mm' },
      { day: 'Mercredi', temp: '32°C', cond: 'Éclaircies', icon: 'fa-cloud-sun', rain: '1.0 mm' },
    ];

    container.innerHTML = days.map(d => `
      <div class="card card-glass" style="text-align: center; padding: 20px;">
        <h4 style="font-size: 15px; margin-bottom: 8px;">${d.day}</h4>
        <i class="fa-solid ${d.icon} text-warning" style="font-size: 36px; margin: 10px 0;"></i>
        <div style="font-size: 22px; font-weight: 800;">${d.temp}</div>
        <p style="font-size: 12px; color: var(--text-secondary); margin-top: 4px;">${d.cond}</p>
        <span class="badge badge-accent mt-3" style="display: inline-block;">Pluie: ${d.rain}</span>
      </div>
    `).join('');
  }

  // Modals & Simulators
  openAddFarmModal() {
    document.getElementById('addFarmModal').classList.add('active');
  }

  closeAddFarmModal() {
    document.getElementById('addFarmModal').classList.remove('active');
  }

  openAddIotModal() {
    document.getElementById('generatedTokenBox').style.display = 'none';
    document.getElementById('submitIotBtn').style.display = 'inline-flex';
    document.getElementById('addIotModal').classList.add('active');
  }

  closeAddIotModal() {
    document.getElementById('addIotModal').classList.remove('active');
  }

  generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      const r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
      return v.toString(16);
    });
  }

  submitNewIotDevice() {
    const name = document.getElementById('newIotName').value || 'Sonde ESP32 Nouvelle';
    const fieldSelect = document.getElementById('newIotField');
    const fieldName = fieldSelect.options[fieldSelect.selectedIndex].text;
    const uuidToken = this.generateUUID();

    document.getElementById('displayUuidToken').innerText = uuidToken;
    document.getElementById('generatedTokenBox').style.display = 'block';
    document.getElementById('submitIotBtn').style.display = 'none';

    this.devices.unshift({
      id: uuidToken,
      name,
      field: fieldName,
      moisture: 0.0,
      temp: 30.0,
      status: 'ATTENTE PREMIER RELEVÉ'
    });

    this.renderDevices();
  }

  submitNewFarm() {
    const name = document.getElementById('newFarmName').value || 'Nouvelle Ferme';
    const region = document.getElementById('newFarmRegion').value;
    const area = parseFloat(document.getElementById('newFarmArea').value) || 2.0;

    this.farms.push({
      id: Date.now(),
      name,
      region,
      area_ha: area,
      fields_count: 1
    });

    this.renderFarms();
    this.closeAddFarmModal();
    alert(`Exploitation "${name}" enregistrée avec succès !`);
  }

  simulateIoTPush() {
    alert('Simulateur ESP32 : Données de télémétrie envoyées avec succès à l\'API Django !');
  }

  async runAiDiagnosis() {
    const cropSelect = document.getElementById('aiCropSelect');
    const fileInput = document.getElementById('aiFileInput');
    const resultBody = document.getElementById('aiResultBody');
    const runBtn = document.getElementById('runAiDiagnoseBtn');

    if (!cropSelect || !resultBody) return;

    const crop = cropSelect.value;
    const file = fileInput && fileInput.files ? fileInput.files[0] : null;

    runBtn.disabled = true;
    runBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Analyse IA en cours...`;
    resultBody.innerHTML = `
      <div style="text-align: center; padding: 40px 20px;">
        <i class="fa-solid fa-brain text-accent fa-spin" style="font-size: 40px; margin-bottom: 15px;"></i>
        <h4 style="font-size: 16px;">Extraction des caractéristiques visuelles par le Moteur IA...</h4>
        <p style="font-size: 12px; color: var(--text-secondary); margin-top: 5px;">Analyse de l'espace chromatique HSV, rapport de nécrose et densité de lésions.</p>
      </div>
    `;

    try {
      const formData = new FormData();
      formData.append('crop_type', crop);
      if (file) formData.append('image', file);

      // Attempt live API call if backend is reachable
      const token = localStorage.getItem('access_token');
      const headers = token ? { 'Authorization': `Bearer ${token}` } : {};

      const response = await fetch(`${API_BASE}/ai/diagnose/`, {
        method: 'POST',
        headers,
        body: formData
      });

      let resData;
      if (response.ok) {
        resData = await response.json();
      } else {
        // Fallback demo simulation if unauthenticated
        resData = this._simulateAiDiagnosis(crop);
      }

      this.renderAiDiagnosisResult(resData);
    } catch (err) {
      console.log('API indisponible, bascule sur l\'IA locale démonstration');
      const resData = this._simulateAiDiagnosis(crop);
      this.renderAiDiagnosisResult(resData);
    } finally {
      runBtn.disabled = false;
      runBtn.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i> Lancer le Diagnostic IA`;
    }
  }

  _simulateAiDiagnosis(crop) {
    const demos = {
      'Maïs': {
        detected_disease: 'Chenille Légionnaire d\'Automne',
        scientific_name: 'Spodoptera frugiperda',
        confidence_score: 0.94,
        affected_area_pct: 22.5,
        severity_level: 'MODÉRÉ',
        symptoms: 'Trous irréguliers et déchiquetures sur les jeunes feuilles. Dépôt de sciure brunâtre dans le cornet.',
        bio_treatment: '• Pulvériser du Bacillus thuringiensis (Bt) au coucher du soleil.\n• Appliquer de l\'huile de Neem purifiée (50 mL pour 10L) au cœur du cornet.',
        chem_treatment: '• Emamectine Benzoate 5% SG (0.5 g/L d\'eau).\n• Intervenir le soir à la tombée de la nuit.',
        prevention: '• Association Maïs/Desmodium (Push-Pull).\n• Pièges à phéromones sexuelles dès le semis.'
      },
      'Riz': {
        detected_disease: 'Pyriculariose du Riz',
        scientific_name: 'Pyricularia oryzae',
        confidence_score: 0.89,
        affected_area_pct: 18.0,
        severity_level: 'MODÉRÉ',
        symptoms: 'Taches en forme de fusée à centre gris clair et bordure brune sur les limbes foliaires.',
        bio_treatment: '• Extrait foliaire d\'Azadirachta indica (Neem).\n• Application de silicium soluble.',
        chem_treatment: '• Tricyclazole 75 WP (0.6 g/L d\'eau).',
        prevention: '• Éviter le surdosage en engrais azoté (Urée).\n• Pratiquer un assec temporaire.'
      },
      'Coton': {
        detected_disease: 'Anthracnose du Coton',
        scientific_name: 'Colletotrichum gossypii',
        confidence_score: 0.91,
        affected_area_pct: 12.0,
        severity_level: 'FAIBLE',
        symptoms: 'Petites taches circulaires rougeâtres à brunes sur cotylédons et feuilles.',
        bio_treatment: '• Traitement bio des semences à l\'huile essentielle d\'Eucalyptus.\n• Pulvérisation de purin de prêle.',
        chem_treatment: '• Carbendazime 50 WP (2 g/L d\'eau).',
        prevention: '• Brûler les tiges de coton après récolte (directives CMDT).'
      },
      'Tomate': {
        detected_disease: 'Mildiou de la Tomate',
        scientific_name: 'Phytophthora infestans',
        confidence_score: 0.96,
        affected_area_pct: 35.0,
        severity_level: 'SÉVÈRE',
        symptoms: 'Grandes taches huileuses verdâtres puis brunes. Feutrage blanc-gris sous les feuilles par temps humide.',
        bio_treatment: '• Application préventive de Bouillie Bordelaise (10 g/L).\n• Pulvériser du lait écumé dilué à 10%.',
        chem_treatment: '• Métalaxyl + Mancozèbe (Ridomil Gold) 2.5 g/L d\'eau.',
        prevention: '• Arroser au pied sans mouiller le feuillage.\n• Tailler les gourmands du bas.'
      }
    };
    return demos[crop] || demos['Maïs'];
  }

  renderAiDiagnosisResult(d) {
    const resultBody = document.getElementById('aiResultBody');
    if (!resultBody) return;

    const confPct = Math.round((d.confidence_score || 0.9) * 100);
    const severityColor = d.severity_level === 'SÉVÈRE' || d.severity_level === 'CRITICAL' ? 'var(--danger)' : d.severity_level === 'MODÉRÉ' ? 'var(--warning)' : 'var(--success)';

    resultBody.innerHTML = `
      <div style="background: rgba(255,255,255,0.03); border-radius: 12px; padding: 18px; border: 1px solid var(--border-color);">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-bottom: 15px;">
          <div>
            <span style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: var(--text-secondary);">Pathologie Détectée</span>
            <h3 style="font-size: 20px; font-weight: 800; color: var(--secondary); margin-top: 2px;">${d.detected_disease}</h3>
            ${d.scientific_name ? `<span style="font-size: 12px; font-style: italic; color: var(--text-secondary);">${d.scientific_name}</span>` : ''}
          </div>
          <div style="text-align: right;">
            <span style="font-size: 11px; color: var(--text-secondary); display: block;">Confiance IA</span>
            <span style="font-size: 22px; font-weight: 800; color: var(--success);">${confPct}%</span>
          </div>
        </div>

        <!-- Metric Badges -->
        <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 18px;">
          <span style="background: rgba(255,255,255,0.06); padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; color: ${severityColor}; border: 1px solid ${severityColor};">
            <i class="fa-solid fa-triangle-exclamation"></i> Sévérité : ${d.severity_level || 'MODÉRÉ'}
          </span>
          <span style="background: rgba(255,255,255,0.06); padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; color: var(--info);">
            <i class="fa-solid fa-chart-pie"></i> Surface Atteinte : ${d.affected_area_pct || 15}%
          </span>
          <span style="background: rgba(255,255,255,0.06); padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; color: var(--primary-light);">
            <i class="fa-solid fa-microscope"></i> Vision ML v2
          </span>
        </div>

        <!-- Symptoms -->
        <div style="margin-bottom: 15px;">
          <h4 style="font-size: 13px; color: var(--secondary); margin-bottom: 5px;"><i class="fa-solid fa-eye"></i> Symptômes Observés :</h4>
          <p style="font-size: 12px; line-height: 1.6; color: var(--text-main);">${d.symptoms}</p>
        </div>

        <!-- Biological Treatment -->
        <div style="background: rgba(46, 204, 113, 0.08); border-left: 3px solid var(--success); padding: 12px; border-radius: 0 8px 8px 0; margin-bottom: 12px;">
          <h4 style="font-size: 13px; color: var(--success); margin-bottom: 5px;"><i class="fa-solid fa-leaf"></i> Traitement Biologique (Priorité 1) :</h4>
          <pre style="font-family: inherit; font-size: 12px; white-space: pre-wrap; margin: 0; color: var(--text-main);">${d.bio_treatment || d.treatment_recommendation}</pre>
        </div>

        <!-- Chemical Treatment -->
        <div style="background: rgba(231, 76, 60, 0.08); border-left: 3px solid var(--danger); padding: 12px; border-radius: 0 8px 8px 0; margin-bottom: 12px;">
          <h4 style="font-size: 13px; color: var(--danger); margin-bottom: 5px;"><i class="fa-solid fa-vial"></i> Traitement Chimique (En cas d'attaque sévère) :</h4>
          <pre style="font-family: inherit; font-size: 12px; white-space: pre-wrap; margin: 0; color: var(--text-main);">${d.chem_treatment || 'Se référer à un agronome agréé.'}</pre>
        </div>

        <!-- Prevention -->
        ${d.prevention ? `
          <div style="background: rgba(52, 152, 219, 0.08); border-left: 3px solid var(--info); padding: 12px; border-radius: 0 8px 8px 0;">
            <h4 style="font-size: 13px; color: var(--info); margin-bottom: 5px;"><i class="fa-solid fa-shield-halved"></i> Mesures Préventives Saison Prochaine :</h4>
            <pre style="font-family: inherit; font-size: 12px; white-space: pre-wrap; margin: 0; color: var(--text-main);">${d.prevention}</pre>
          </div>
        ` : ''}
      </div>
    `;
  }

  async fetchBackendData() {
    try {
      const res = await fetch(`${API_BASE}/farms/farms/`);
      if (res.ok) {
        const data = await res.json();
        if (data.results && data.results.length > 0) {
          this.farms = data.results;
          this.renderFarms();
        }
      }
    } catch (e) {
      console.log('Mode Démonstration Web actif.');
    }
  }
}

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
  window.app = new SeneHakiliApp();
});
