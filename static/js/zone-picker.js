(() => {
    const selects = document.querySelectorAll('select[data-zone-picker="true"]');
    selects.forEach((select, index) => {
        const allOptions = Array.from(select.options).map((option) => ({
            value: option.value,
            text: option.textContent.trim(),
        }));
        const zoneOptions = allOptions.filter((opt) => opt.value !== "");
        if (!zoneOptions.length) {
            return;
        }

        const datalistId = `zone-picker-suggestions-${index}`;
        const datalist = document.createElement("datalist");
        datalist.id = datalistId;
        zoneOptions.forEach((opt) => {
            const optionEl = document.createElement("option");
            optionEl.value = opt.text;
            datalist.appendChild(optionEl);
        });

        const searchInput = document.createElement("input");
        searchInput.type = "search";
        searchInput.className = "form-control mb-2";
        searchInput.setAttribute("list", datalistId);
        searchInput.setAttribute("autocomplete", "off");
        searchInput.setAttribute("aria-label", "Search zones");
        searchInput.placeholder = "Type to search zones (e.g. Banilad, Talisay)...";

        const selected = zoneOptions.find((opt) => opt.value === select.value);
        if (selected) {
            searchInput.value = selected.text;
        }

        select.parentNode.insertBefore(searchInput, select);
        select.parentNode.insertBefore(datalist, select);

        const rebuildSelect = (query) => {
            const normalized = query.trim().toLowerCase();
            const currentValue = select.value;
            const exactMatch = zoneOptions.find((opt) => opt.text.toLowerCase() === normalized);

            select.innerHTML = "";
            allOptions.forEach((opt) => {
                const isPlaceholder = opt.value === "";
                const matches = !normalized || opt.text.toLowerCase().includes(normalized);
                if (isPlaceholder || matches) {
                    const optionEl = document.createElement("option");
                    optionEl.value = opt.value;
                    optionEl.textContent = opt.text;
                    select.appendChild(optionEl);
                }
            });

            if (exactMatch) {
                select.value = exactMatch.value;
            } else if (Array.from(select.options).some((opt) => opt.value === currentValue)) {
                select.value = currentValue;
            } else {
                select.value = "";
            }
        };

        searchInput.addEventListener("input", () => {
            rebuildSelect(searchInput.value);
        });

        select.addEventListener("change", () => {
            const chosen = zoneOptions.find((opt) => opt.value === select.value);
            if (chosen) {
                searchInput.value = chosen.text;
            }
        });
    });
})();
