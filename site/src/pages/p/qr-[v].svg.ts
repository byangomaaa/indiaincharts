// /p/qr-{v}.svg: the in-content promo's QR code of its tagged website address, one per variant (src/lib/promo.ts).
import { qrSvg, webUrl } from "../../lib/promo.ts";
import { VARIANTS, type PromoId } from "../../strings/promo.ts";

export function getStaticPaths() {
  return (Object.keys(VARIANTS) as PromoId[]).map((v) => ({ params: { v: v.toLowerCase() }, props: { v } }));
}

export function GET({ props }: { props: { v: PromoId } }) {
  return new Response(qrSvg(webUrl(props.v)), { headers: { "Content-Type": "image/svg+xml" } });
}
