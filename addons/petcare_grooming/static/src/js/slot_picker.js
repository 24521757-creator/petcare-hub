/** @odoo-module **/

function initGroomingSlotPicker(root) {
    if (root.dataset.ready) return;
    const cards = [...root.querySelectorAll('.pc-slot-radio-card')];
    const filters = root.querySelector('.pc-slot-filters');
    const servicesNode = root.querySelector('.pc-slot-services');
    const daysNode = root.querySelector('.pc-slot-days');
    if (!cards.length || !filters || !servicesNode || !daysNode) return;

    const dayKey = new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit'});
    const dayLabel = new Intl.DateTimeFormat('vi-VN', {timeZone: 'Asia/Ho_Chi_Minh', weekday: 'short', day: '2-digit', month: '2-digit'});
    const timeLabel = new Intl.DateTimeFormat('vi-VN', {timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit', hour12: false});
    const entries = cards.map(card => {
        const date = new Date(card.dataset.start.replace(' ', 'T') + 'Z');
        if (Number.isNaN(date.getTime())) return null;
        return {card, date, day: dayKey.format(date), service: card.dataset.serviceId, name: card.dataset.serviceName};
    });
    if (entries.some(entry => !entry)) return; // Giữ danh sách gốc nếu thời gian không hợp lệ.
    root.dataset.ready = '1';
    let service = entries[0].service;
    let day = entries[0].day;
    const services = [...new Map(entries.map(entry => [entry.service, entry.name])).entries()];
    const button = (label, selected, callback, className) => {
        const el = document.createElement('button');
        el.type = 'button';
        el.className = className;
        el.textContent = label;
        el.setAttribute('aria-pressed', String(selected));
        el.addEventListener('click', callback);
        return el;
    };
    function clearChoice() {
        for (const entry of entries) entry.card.querySelector('input').checked = false;
    }
    function render() {
        servicesNode.replaceChildren(...services.map(([id, name]) => button(name, service === id, () => {
            if (service === id) return;
            service = id;
            day = entries.find(entry => entry.service === id).day;
            clearChoice(); render();
        }, 'pc-slot-filter-button')));
        const serviceEntries = entries.filter(entry => entry.service === service);
        const days = [...new Map(serviceEntries.map(entry => [entry.day, entry.date])).entries()];
        daysNode.replaceChildren(...days.map(([key, date]) => button(dayLabel.format(date), day === key, () => {
            if (day === key) return;
            day = key; clearChoice(); render();
        }, 'pc-slot-day-button')));
        for (const entry of entries) {
            entry.card.hidden = entry.service !== service || entry.day !== day;
            const info = entry.card.querySelector('.pc-slot-radio-info');
            const title = info.querySelector('strong');
            const dateText = info.querySelector('span');
            title.textContent = timeLabel.format(entry.date);
            dateText.hidden = true;
        }
    }
    filters.hidden = false;
    render();
}
function initAllGroomingSlotPickers() {
    document.querySelectorAll('[data-pc-slot-picker]').forEach(initGroomingSlotPicker);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initAllGroomingSlotPickers);
else initAllGroomingSlotPickers();
