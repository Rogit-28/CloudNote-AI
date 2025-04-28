use serde_json::Value;
use uuid::Uuid;

use crate::models::database::*;

/// Apply filters to rows in-memory.
pub fn apply_filters(rows: &[DatabaseRow], filters: &[FilterRule]) -> Vec<DatabaseRow> {
    rows.iter()
        .filter(|row| filters.iter().all(|f| matches_filter(row, f)))
        .cloned()
        .collect()
}

fn matches_filter(row: &DatabaseRow, filter: &FilterRule) -> bool {
    let cell = row.cells.get(&filter.property_id);
    match filter.operator.as_str() {
        "equals" => cell == Some(&filter.value),
        "not_equals" => cell != Some(&filter.value),
        "contains" => {
            cell.and_then(|c| c.as_str())
                .map(|s| filter.value.as_str().map(|v| s.contains(v)).unwrap_or(false))
                .unwrap_or(false)
        }
        "is_empty" => cell.is_none() || cell == Some(&Value::Null),
        "is_not_empty" => cell.is_some() && cell != Some(&Value::Null),
        "greater_than" => {
            match (cell.and_then(|c| c.as_f64()), filter.value.as_f64()) {
                (Some(a), Some(b)) => a > b,
                _ => false,
            }
        }
        "less_than" => {
            match (cell.and_then(|c| c.as_f64()), filter.value.as_f64()) {
                (Some(a), Some(b)) => a < b,
                _ => false,
            }
        }
        _ => true,
    }
}

/// Sort rows by the given rules.
pub fn apply_sorts(rows: &mut Vec<DatabaseRow>, sorts: &[SortRule]) {
    rows.sort_by(|a, b| {
        for rule in sorts {
            let va = a.cells.get(&rule.property_id);
            let vb = b.cells.get(&rule.property_id);
            let cmp = compare_values(va, vb);
            let cmp = if rule.direction == SortDirection::Descending { cmp.reverse() } else { cmp };
            if cmp != std::cmp::Ordering::Equal {
                return cmp;
            }
        }
        std::cmp::Ordering::Equal
    });
}

fn compare_values(a: Option<&Value>, b: Option<&Value>) -> std::cmp::Ordering {
    match (a, b) {
        (None, None) => std::cmp::Ordering::Equal,
        (None, Some(_)) => std::cmp::Ordering::Less,
        (Some(_), None) => std::cmp::Ordering::Greater,
        (Some(va), Some(vb)) => {
            if let (Some(na), Some(nb)) = (va.as_f64(), vb.as_f64()) {
                return na.partial_cmp(&nb).unwrap_or(std::cmp::Ordering::Equal);
            }
            let sa = va.as_str().unwrap_or("");
            let sb = vb.as_str().unwrap_or("");
            sa.cmp(sb)
        }
    }
}

/// Group rows by a property value (for kanban view).
pub fn group_by_property(
    rows: &[DatabaseRow],
    property_id: &str,
) -> std::collections::HashMap<String, Vec<DatabaseRow>> {
    let mut groups: std::collections::HashMap<String, Vec<DatabaseRow>> = std::collections::HashMap::new();
    for row in rows {
        let key = row.cells.get(property_id)
            .and_then(|v| v.as_str())
            .unwrap_or("No Value")
            .to_string();
        groups.entry(key).or_default().push(row.clone());
    }
    groups
}

/// Validate that cells match the property definitions.
pub fn validate_cells(cells: &Value, properties: &[PropertyDefinition]) -> Result<(), String> {
    let obj = cells.as_object().ok_or("cells must be a JSON object")?;
    let prop_ids: std::collections::HashSet<&str> = properties.iter().map(|p| p.id.as_str()).collect();
    for key in obj.keys() {
        if !prop_ids.contains(key.as_str()) {
            return Err(format!("unknown property id: {key}"));
        }
    }
    Ok(())
}

/// Generate a unique property ID.
pub fn generate_property_id() -> String {
    Uuid::new_v4().to_string()[..8].to_string()
}
