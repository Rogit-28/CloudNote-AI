/**
 * Connector routing algorithms for the canvas system.
 */

export interface Point { x: number; y: number; }
export interface Bounds { x: number; y: number; width: number; height: number; }
export type ConnectorKind = "straight" | "curved" | "elbow";

export function getAnchorPoint(bounds: Bounds, toward: Point): Point {
  const cx = bounds.x + bounds.width / 2, cy = bounds.y + bounds.height / 2;
  const dx = toward.x - cx, dy = toward.y - cy;
  if (Math.abs(dx) * bounds.height > Math.abs(dy) * bounds.width) {
    return dx > 0 ? { x: bounds.x + bounds.width, y: cy } : { x: bounds.x, y: cy };
  }
  return dy > 0 ? { x: cx, y: bounds.y + bounds.height } : { x: cx, y: bounds.y };
}

export function elbowRoute(from: Point, to: Point): Point[] {
  const midX = (from.x + to.x) / 2;
  return [from, { x: midX, y: from.y }, { x: midX, y: to.y }, to];
}

export function curvedControlPoint(from: Point, to: Point): Point {
  return { x: (from.x + to.x) / 2, y: from.y };
}

export function resolveConnectorEndpoints(
  fromBounds: Bounds | null, toBounds: Bounds | null, fromPoint: Point, toPoint: Point,
): { from: Point; to: Point } {
  const effectiveFrom = fromBounds ? getAnchorPoint(fromBounds, toPoint) : fromPoint;
  const effectiveTo = toBounds ? getAnchorPoint(toBounds, fromPoint) : toPoint;
  return { from: effectiveFrom, to: effectiveTo };
}

export function pointToSegmentDistance(px: number, py: number, ax: number, ay: number, bx: number, by: number): number {
  const abx = bx - ax, aby = by - ay, apx = px - ax, apy = py - ay;
  const ab2 = abx * abx + aby * aby;
  if (ab2 === 0) return Math.sqrt(apx * apx + apy * apy);
  let t = Math.max(0, Math.min(1, (apx * abx + apy * aby) / ab2));
  const dx = px - (ax + t * abx), dy = py - (ay + t * aby);
  return Math.sqrt(dx * dx + dy * dy);
}
