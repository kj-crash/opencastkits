(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const state = { pending: false, devicesReady: false, deviceError: false, active: [], generation: 0 };
  const option = (value, label) => { const node = document.createElement('option'); node.value = value; node.textContent = label; return node; };
  function message(value, type = '') { const node = $('#message'); node.textContent = value; node.className = 'status ' + type; }
  async function request(path, method = 'GET', body) {
    const response = await fetch(path, body === undefined ? { method } : { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
    return data;
  }
  function updateDestination() {
    const castRequired = $('#destination').value !== 'live';
    $('#cast-row').hidden = !castRequired;
    $('#show').disabled = state.pending || !$('#screen').value || castRequired && (!state.devicesReady || !$('#cast').value);
  }
  function setPending(pending) {
    state.pending = pending;
    $('#clear').disabled = pending || !state.active.length;
    $('#refresh').disabled = pending;
    updateDestination();
  }
  function renderScreens(data) {
    const screen = $('#screen'), selected = screen.value; screen.replaceChildren();
    (data.candidates || []).forEach(item => screen.append(option(`candidate:${item.id}`, `Live data · ${(item.source || item.provider || 'provider').toUpperCase()} · ${item.title}`)));
    (data.samples || []).forEach(item => screen.append(option(`sample:${item.id}`, `Sample · ${(item.provider || '').toUpperCase()} · ${item.title}`)));
    if (!screen.children.length) screen.append(option('', 'No test screens are available'));
    if ([...screen.options].some(item => item.value === selected)) screen.value = selected;
    state.active = data.active || [];
    $('#clear').disabled = state.pending || !state.active.length;
    $('#active-test').textContent = state.active.length ? `Requested: ${state.active.map(item => {
      const destination = item.targets?.includes('hubs') && item.targets?.includes('kiosk') ? 'Live / Kiosk + Cast' : item.targets?.includes('hubs') ? 'Cast' : 'Live / Kiosk';
      const expiry = item.expires ? ` · expires ${new Date(item.expires).toLocaleTimeString()}` : '';
      return `${item.title || item.id} → ${destination}${expiry}`;
    }).join('; ')}. Display can defer a test while playback or kiosk interaction is active.` : 'No temporary test is active.';
  }
  function renderDevices(data) {
    const cast = $('#cast'), selected = cast.value; cast.replaceChildren(); const displays = (data.devices || []).filter(item => !String(item.model || '').toLowerCase().includes('audio'));
    displays.forEach(item => { const node = option(item.ip, `${item.name || item.ip} · ${item.ip}`); node.selected = item.ip === selected || (!selected && item.ip === data.current); cast.append(node); });
    if (!cast.children.length) cast.append(option('', 'No Cast displays discovered'));
    state.devicesReady = true; state.deviceError = false;
    $('#cast-status').textContent = displays.length ? `${displays.length} Cast display${displays.length === 1 ? '' : 's'} ready.` : 'No Cast displays found. Live / Kiosk tests remain available.';
    updateDestination();
  }
  async function load(announce = true) {
    const generation = ++state.generation;
    if (announce) message('Loading available screens…');
    $('#cast-status').textContent = 'Discovering Cast displays…';
    let screens;
    try {
      screens = await request('/api/screen-test');
      if (generation !== state.generation) return;
      renderScreens(screens);
      if (announce) message((screens.active || []).length ? 'A temporary test is active.' : 'Choose a screen to preview.');
    } catch (error) { if (generation !== state.generation) return; $('#screen').replaceChildren(option('', 'Screen samples unavailable')); state.active = []; $('#clear').disabled = true; updateDestination(); message(`Screen samples unavailable: ${error.message}`, 'error'); return; }
    // Cast discovery is optional for Live / Kiosk and must never hold up samples.
    request('/devices').then(data => { if (generation === state.generation) renderDevices(data); }).catch(() => {
      if (generation !== state.generation) return;
      state.devicesReady = true; state.deviceError = true; $('#cast').replaceChildren(option('', 'Cast discovery unavailable')); $('#cast-status').textContent = 'Cast discovery unavailable. Live / Kiosk tests remain available.'; updateDestination();
    });
    updateDestination();
  }
  async function refresh() { setPending(true); try { await load(); } finally { setPending(false); } }
  $('#destination').addEventListener('change', updateDestination); $('#refresh').onclick = refresh;
  $('#show').onclick = async () => {
    const selected = $('#screen').value; const separator = selected.indexOf(':');
    if (separator <= 0) return message('Select an available screen first.', 'error');
    const kind = selected.slice(0, separator); const id = selected.slice(separator + 1);
    if (!id) return message('Select an available screen first.', 'error');
    const payload = { destination: $('#destination').value, durationSeconds: Number($('#duration').value), castTarget: $('#cast').value };
    if (payload.destination !== 'live' && (!state.devicesReady || !payload.castTarget)) return message('Wait for a Cast display, or choose Live / Kiosk.', 'error');
    payload[kind === 'candidate' ? 'candidateId' : 'sampleId'] = id;
    setPending(true); message('Starting temporary screen…');
    try { const result = await request('/api/screen-test', 'POST', payload); await load(false); const destination = payload.destination === 'live' ? 'Live / Kiosk' : payload.destination === 'both' ? `Live / Kiosk and ${result.cast?.name || 'Cast'}` : result.cast?.name || 'Cast'; message(`Requested ${result.context.title} for ${destination}. Cast launch and screen delivery are not confirmed; active playback or kiosk interaction can defer the test.`, 'success'); }
    catch (error) { message(error.message, 'error'); } finally { setPending(false); }
  };
  $('#clear').onclick = async () => { setPending(true); try { const result = await request('/api/screen-test', 'DELETE'); await load(false); message(`Cleared ${result.removed} temporary screen${result.removed === 1 ? '' : 's'}.`, 'success'); } catch (error) { message(error.message, 'error'); } finally { setPending(false); } };
  refresh();
})();
