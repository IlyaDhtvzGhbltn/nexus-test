import plus from './icons/plus.png';
import gear from './icons/gear.png';
import cross from './icons/cross.png';
import check from './icons/check.png';

const ICONS = { plus, gear, cross, check } as const;

export default function BrandIcon({
  name,
  size = 20,
  invert = false,
}: {
  name: keyof typeof ICONS;
  size?: number;
  invert?: boolean;
}) {
  return (
    <img
      src={ICONS[name]}
      alt=""
      width={size}
      height={size}
      style={{ display: 'block', filter: invert ? 'brightness(0) invert(1)' : undefined }}
    />
  );
}
