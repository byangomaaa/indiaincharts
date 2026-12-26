// /promo/qr-{v}.svg: the sidebar promo's QR code of its tagged website address, one per sidebar variant (src/lib/promo.ts).
import { SIDE_ROTATION, qrSvg, webUrl } from "../../lib/promo.ts";
import type { PromoId } from "../../strings/promo.ts";

export function getStaticPaths() {
  return SIDE_ROTATION.map((v) => ({ params: { v: v.toLowerCase() }, props: { v } }));
}

export function GET({ props }: { props: { v: PromoId } }) {
  return new Response(qrSvg(webUrl(props.v)), { headers: { "Content-Type": "image/svg+xml" } });
}
