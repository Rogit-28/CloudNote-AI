<script>
  let {
    rows = [],
    properties = [],
    calendarByProperty = null,
    onSelectDate,
  } = $props();

  let currentDate = $state(new Date());
  let year = $derived(currentDate.getFullYear());
  let month = $derived(currentDate.getMonth());
  let monthName = $derived(currentDate.toLocaleString("default", { month: "long", year: "numeric" }));
  let calendarDays = $derived(buildCalendar());

  function buildCalendar() {
    const first = new Date(year, month, 1);
    const last = new Date(year, month + 1, 0);
    const startDay = first.getDay();
    const totalDays = last.getDate();
    const days = [];
    for (let i = 0; i < startDay; i++) days.push({ date: null, events: [] });
    for (let d = 1; d <= totalDays; d++) {
      const dateStr = year + "-" + String(month + 1).padStart(2, "0") + "-" + String(d).padStart(2, "0");
      const events = calendarByProperty ? rows.filter((r) => { const v = r.cells?.[calendarByProperty]; return v && String(v).startsWith(dateStr); }) : [];
      days.push({ date: dateStr, day: d, events });
    }
    return days;
  }

  function getTitleProp() { return properties.find((p) => p.property_type === "title"); }
  function getRowTitle(row) { const tp = getTitleProp(); return tp ? (row.cells?.[tp.id] ?? "Untitled") : "Untitled"; }
  function prevMonth() { currentDate = new Date(year, month - 1, 1); }
  function nextMonth() { currentDate = new Date(year, month + 1, 1); }
  function today() { currentDate = new Date(); }
</script>

<div class="calendar-view">
  <header class="cal-header">
    <button onclick={prevMonth}>&larr;</button>
    <span class="cal-title">{monthName}</span>
    <button onclick={nextMonth}>&rarr;</button>
    <button class="today-btn" onclick={today}>Today</button>
  </header>
  <div class="cal-grid">
    {#each ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"] as day}
      <div class="cal-day-header">{day}</div>
    {/each}
    {#each calendarDays as cell}
      <div class="cal-cell" class:empty={!cell.date} class:has-events={cell.events?.length > 0} onclick={() => cell.date && onSelectDate?.(cell.date)}>
        {#if cell.date}
          <span class="day-number">{cell.day}</span>
          {#each cell.events.slice(0, 3) as event}
            <div class="cal-event" title={getRowTitle(event)}>{getRowTitle(event)}</div>
          {/each}
          {#if cell.events.length > 3}<div class="more-events">+{cell.events.length - 3} more</div>{/if}
        {/if}
      </div>
    {/each}
  </div>
</div>

<style>
  .calendar-view { font-size: 0.875rem; }
  .cal-header { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem; }
  .cal-header button { padding: 0.25rem 0.75rem; background: var(--color-bg-secondary, #f5f5f5); border: 1px solid var(--color-border, #e5e5e5); border-radius: 4px; cursor: pointer; font: inherit; }
  .cal-title { font-weight: 600; font-size: 1.1rem; flex: 1; text-align: center; }
  .today-btn { margin-left: auto; }
  .cal-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 1px; background: var(--color-border, #e5e5e5); border: 1px solid var(--color-border, #e5e5e5); border-radius: 6px; overflow: hidden; }
  .cal-day-header { background: var(--color-bg-secondary, #fafafa); padding: 0.5rem; text-align: center; font-weight: 600; font-size: 0.75rem; color: var(--color-text-secondary, #666); }
  .cal-cell { background: white; min-height: 80px; padding: 0.25rem; cursor: pointer; }
  .cal-cell:hover:not(.empty) { background: var(--color-bg-hover, #f9fafb); }
  .cal-cell.empty { background: var(--color-bg-secondary, #fafafa); cursor: default; }
  .day-number { font-size: 0.8rem; font-weight: 600; color: var(--color-text-secondary, #666); display: block; margin-bottom: 0.125rem; }
  .cal-event { font-size: 0.7rem; padding: 0.125rem 0.25rem; background: var(--color-primary-light, #dbeafe); color: var(--color-primary, #2563eb); border-radius: 3px; margin-bottom: 1px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .more-events { font-size: 0.65rem; color: var(--color-text-tertiary, #999); }
</style>
