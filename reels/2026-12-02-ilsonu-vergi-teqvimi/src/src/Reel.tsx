import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

const BLUE = '#113057';
const GOLD = '#EEAD2C';
const WHITE = '#FFFFFF';
const FONT = 'Montserrat, Inter, sans-serif';

export const TOTAL = 930; // 31 s @ 30 fps

const useIn = (delay = 0) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping: 14}});
};

const Rise: React.FC<{delay?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({delay = 0, children, style}) => {
  const p = useIn(delay);
  return (
    <div style={{opacity: p, transform: `translateY(${(1 - p) * 60}px)`, ...style}}>{children}</div>
  );
};

const Frame: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{backgroundColor: BLUE, fontFamily: FONT, color: WHITE}}>
    <div style={{position: 'absolute', top: 210, left: 90, right: 90, display: 'flex', alignItems: 'center', gap: 18}}>
      <div style={{width: 18, height: 18, borderRadius: 9, background: GOLD}} />
      <div style={{fontSize: 34, fontWeight: 700, letterSpacing: 3, color: GOLD}}>Z AND Z FINANCE</div>
    </div>
    <AbsoluteFill style={{padding: '330px 90px 330px', justifyContent: 'center'}}>{children}</AbsoluteFill>
  </AbsoluteFill>
);

const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const shake = Math.sin(frame / 3) * interpolate(frame, [40, 70], [6, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Frame>
      <Rise><div style={{fontSize: 64, fontWeight: 600, opacity: 0.85}}>İl bitir…</div></Rise>
      <Rise delay={10}>
        <div style={{fontSize: 150, fontWeight: 800, color: GOLD, lineHeight: 1.05, marginTop: 20, transform: `translateX(${shake}px)`}}>31 dekabr</div>
      </Rise>
      <Rise delay={30}>
        <div style={{fontSize: 70, fontWeight: 700, lineHeight: 1.2, marginTop: 50}}>Vergi hesabatlarına hazırsınız?</div>
      </Rise>
    </Frame>
  );
};

const DeadlineCard: React.FC<{label: string; who: string; what: string; date: string}> = ({label, who, what, date}) => {
  const frame = useCurrentFrame();
  const glow = interpolate(frame, [60, 90], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Frame>
      <Rise><div style={{fontSize: 46, fontWeight: 700, color: GOLD, letterSpacing: 2}}>{label}</div></Rise>
      <Rise delay={8}><div style={{fontSize: 80, fontWeight: 800, lineHeight: 1.1, marginTop: 24}}>{who}</div></Rise>
      <Rise delay={20}><div style={{fontSize: 54, fontWeight: 500, lineHeight: 1.3, marginTop: 36, opacity: 0.9}}>{what}</div></Rise>
      <Rise delay={45}>
        <div
          style={{
            marginTop: 70,
            border: `6px solid ${GOLD}`,
            borderRadius: 28,
            padding: '36px 40px',
            background: `rgba(238,173,44,${0.12 + glow * 0.1})`,
            boxShadow: `0 0 ${glow * 60}px rgba(238,173,44,0.5)`,
          }}
        >
          <div style={{fontSize: 42, fontWeight: 600, opacity: 0.85}}>Son tarix</div>
          <div style={{fontSize: 92, fontWeight: 800, color: GOLD, lineHeight: 1.1}}>{date}</div>
        </div>
      </Rise>
    </Frame>
  );
};

const BigNumber: React.FC = () => {
  const frame = useCurrentFrame();
  const n = Math.round(interpolate(frame, [10, 60], [0, 20], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const pop = useIn(60);
  return (
    <Frame>
      <Rise><div style={{fontSize: 56, fontWeight: 600, lineHeight: 1.3}}>Bayramdan sonra ilk son tarix:</div></Rise>
      <div style={{fontSize: 400, fontWeight: 800, color: GOLD, lineHeight: 1, marginTop: 30, transform: `scale(${1 + pop * 0.05})`}}>{n}</div>
      <div style={{fontSize: 130, fontWeight: 800, letterSpacing: 6}}>YANVAR</div>
      <Rise delay={70}>
        <div style={{fontSize: 50, fontWeight: 500, marginTop: 50, lineHeight: 1.3, opacity: 0.9}}>Tətil günləri sənədləri unutdurmasın.</div>
      </Rise>
    </Frame>
  );
};

const Checklist: React.FC = () => {
  const items = ['Qaimə və çekləri toplayın', 'Kassa və bank qalıqlarını yoxlayın', 'Şəxsi kabinetdə vergi borcunu yoxlayın'];
  return (
    <Frame>
      <Rise><div style={{fontSize: 80, fontWeight: 800, color: GOLD}}>İndidən edin:</div></Rise>
      {items.map((t, i) => (
        <Rise key={t} delay={15 + i * 18} style={{display: 'flex', alignItems: 'center', gap: 34, marginTop: 56}}>
          <div style={{flex: '0 0 84px', height: 84, borderRadius: 20, background: GOLD, color: BLUE, fontSize: 60, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>✓</div>
          <div style={{fontSize: 56, fontWeight: 700, lineHeight: 1.2}}>{t}</div>
        </Rise>
      ))}
    </Frame>
  );
};

const Final: React.FC = () => (
  <Frame>
    <Rise><div style={{fontSize: 70, fontWeight: 800, lineHeight: 1.2}}>Hesabatları biz hazırlayaq — siz bayramı rahat keçirin.</div></Rise>
    <Rise delay={20}>
      <div style={{marginTop: 70, background: GOLD, color: BLUE, borderRadius: 28, padding: '40px 44px'}}>
        <div style={{fontSize: 42, fontWeight: 700}}>Pulsuz məsləhət • WhatsApp</div>
        <div style={{fontSize: 78, fontWeight: 800, marginTop: 10}}>+994 55 260 06 88</div>
      </div>
    </Rise>
    <Rise delay={35}><div style={{fontSize: 52, fontWeight: 700, marginTop: 50}}>@muhasib_zahir_bagirov</div></Rise>
    <Rise delay={45}><div style={{fontSize: 46, fontWeight: 500, fontStyle: 'italic', color: GOLD, marginTop: 24}}>Sizin etibarlı müttəfiqiniz</div></Rise>
  </Frame>
);

export const Reel: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: BLUE}}>
    <Sequence from={0} durationInFrames={120}><Hook /></Sequence>
    <Sequence from={120} durationInFrames={195}>
      <DeadlineCard label="SADƏLƏŞDİRİLMİŞ VERGİ" who="IV rüb" what="Bəyannamənin təqdimi və verginin ödənişi" date="20 yanvaradək" />
    </Sequence>
    <Sequence from={315} durationInFrames={180}>
      <DeadlineCard label="MƏNFƏƏT VERGİSİ" who="2026-cı il üzrə" what="İllik bəyannamə və yekun ödəniş" date="31 martadək" />
    </Sequence>
    <Sequence from={495} durationInFrames={165}><BigNumber /></Sequence>
    <Sequence from={660} durationInFrames={135}><Checklist /></Sequence>
    <Sequence from={795} durationInFrames={135}><Final /></Sequence>
  </AbsoluteFill>
);
