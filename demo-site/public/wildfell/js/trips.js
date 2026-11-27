const chips = document.querySelectorAll("[data-filter-chip]");
const cards = document.querySelectorAll("[data-trip-card]");

chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    const filter = chip.dataset.filterChip;

    chips.forEach((other) => {
      other.dataset.state = other === chip ? "active" : "idle";
      other.setAttribute("aria-pressed", other === chip ? "true" : "false");
    });

    cards.forEach((card) => {
      const regions = card.dataset.regions.split(" ");
      card.dataset.state = filter === "all" || regions.includes(filter) ? "shown" : "hidden";
    });
  });
});
