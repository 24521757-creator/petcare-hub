/** @odoo-module **/

function initGroomingSlotPicker(root) {
    if (root.dataset.ready) return;
    const cards = [...root.querySelectorAll('.pc-slot-radio-card')];
    const filters = root.querySelector('.pc-slot-filters');
    const servicesNode = root.querySelector('.pc-slot-services');
    const daysNode = root.querySelector('.pc-slot-days');
    const dayPrev = root.querySelector('[data-pc-day-prev]');
    const dayNext = root.querySelector('[data-pc-day-next]');
    if (!cards.length || !filters || !servicesNode || !daysNode) return;

    const dayKey = new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit'});
    const weekdayLabel = new Intl.DateTimeFormat('vi-VN', {timeZone: 'Asia/Ho_Chi_Minh', weekday: 'short'});
    const dateLabel = new Intl.DateTimeFormat('vi-VN', {timeZone: 'Asia/Ho_Chi_Minh', day: '2-digit', month: '2-digit'});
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
    const form = root.closest('form');
    const petSelect = form?.querySelector('#pet_id');
    const estimateValue = form?.querySelector('[data-pc-estimate-value]');
    const estimateCard = estimateValue?.closest('[data-pc-estimate]');
    let estimateRequest = 0;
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
    function updateDayNav() {
        if (!dayPrev || !dayNext) return;
        dayPrev.disabled = daysNode.scrollLeft <= 2;
        dayNext.disabled = daysNode.scrollLeft + daysNode.clientWidth >= daysNode.scrollWidth - 2;
    }
    function dateButton(key, date, count) {
        const el = button('', day === key, () => {
            if (day === key) return;
            day = key;
            clearChoice();
            render();
        }, 'pc-slot-day-button');
        const weekday = document.createElement('span');
        weekday.className = 'pc-slot-day-weekday';
        weekday.textContent = weekdayLabel.format(date);
        const dateText = document.createElement('strong');
        dateText.className = 'pc-slot-day-date';
        dateText.textContent = dateLabel.format(date);
        const countText = document.createElement('span');
        countText.className = 'pc-slot-day-count';
        countText.textContent = `${count} khung giờ`;
        el.replaceChildren(weekday, dateText, countText);
        el.setAttribute('aria-label', `${weekday.textContent}, ${dateText.textContent}, ${count} khung giờ còn trống`);
        return el;
    }
    async function updateEstimate() {
        if (!petSelect || !estimateValue) return;
        const requestNumber = ++estimateRequest;
        if (!petSelect.value) {
            if (estimateCard) estimateCard.dataset.state = 'empty';
            estimateValue.textContent = 'Chọn thú cưng và dịch vụ để xem giá ước tính.';
            return;
        }

        if (estimateCard) estimateCard.dataset.state = 'loading';
        estimateValue.textContent = 'Đang tính giá ước tính...';
        const params = new URLSearchParams({pet_id: petSelect.value, service_id: service});
        try {
            const response = await fetch(`/grooming/estimate?${params}`, {credentials: 'same-origin'});
            const result = await response.json();
            if (requestNumber !== estimateRequest) return;
            if (!response.ok) {
                if (estimateCard) estimateCard.dataset.state = 'error';
                estimateValue.textContent = result.error || 'Không thể tính giá ước tính.';
                return;
            }
            const price = Number(result.price);
            if (!Number.isFinite(price)) throw new Error('Invalid estimate');
            if (estimateCard) estimateCard.dataset.state = 'ready';
            estimateValue.textContent = `${new Intl.NumberFormat('vi-VN').format(price)} ${result.currency_symbol || ''}`.trim();
        } catch (_error) {
            if (requestNumber === estimateRequest) {
                if (estimateCard) estimateCard.dataset.state = 'error';
                estimateValue.textContent = 'Không thể tính giá ước tính. Vui lòng thử lại.';
            }
        }
    }
    function render() {
        servicesNode.replaceChildren(...services.map(([id, name]) => button(name, service === id, () => {
            if (service === id) return;
            service = id;
            day = entries.find(entry => entry.service === id).day;
            clearChoice(); render(); daysNode.scrollLeft = 0; updateDayNav(); updateEstimate();
        }, 'pc-slot-filter-button')));
        const serviceEntries = entries.filter(entry => entry.service === service);
        const days = [...new Map(serviceEntries.map(entry => [entry.day, entry.date])).entries()];
        const dayScroll = daysNode.scrollLeft;
        daysNode.replaceChildren(...days.map(([key, date]) =>
            dateButton(key, date, serviceEntries.filter(entry => entry.day === key).length)
        ));
        daysNode.scrollLeft = dayScroll;
        requestAnimationFrame(updateDayNav);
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
    dayPrev?.addEventListener('click', () => daysNode.scrollBy({left: -daysNode.clientWidth * 0.8, behavior: 'smooth'}));
    dayNext?.addEventListener('click', () => daysNode.scrollBy({left: daysNode.clientWidth * 0.8, behavior: 'smooth'}));
    daysNode.addEventListener('scroll', updateDayNav, {passive: true});
    window.addEventListener('resize', updateDayNav);
    render();
    petSelect?.addEventListener('change', updateEstimate);
    updateEstimate();
}
function initAllGroomingSlotPickers() {
    document.querySelectorAll('[data-pc-slot-picker]').forEach(initGroomingSlotPicker);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initAllGroomingSlotPickers);
else initAllGroomingSlotPickers();
