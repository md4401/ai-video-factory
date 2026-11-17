import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

type P = {titulo: string; subtitulo: string; cor1: string; cor2: string};

// Titulo animado: fundo em gradiente movel, barra de destaque, titulo e subtitulo com spring e fade-out final.
export const Motion: React.FC<P> = ({titulo, subtitulo, cor1, cor2}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames, width, height} = useVideoConfig();
  const vertical = height > width;
  const entrada = spring({frame, fps, config: {damping: 14}});
  const sub = spring({frame: frame - 12, fps, config: {damping: 16}});
  const barra = interpolate(frame, [0, 24], [0, 1], {extrapolateRight: 'clamp'});
  const saida = interpolate(frame, [durationInFrames - 15, durationInFrames], [1, 0], {extrapolateLeft: 'clamp'});
  const ang = 135 + frame * 0.6;
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(${ang}deg, ${cor1}, ${cor2})`,
        justifyContent: 'center',
        alignItems: 'center',
        opacity: saida,
        fontFamily: 'Arial, Helvetica, sans-serif',
        color: 'white',
        textAlign: 'center',
        padding: 80,
      }}
    >
      <div style={{fontSize: vertical ? 110 : 140, fontWeight: 800, transform: `translateY(${(1 - entrada) * 80}px) scale(${0.9 + 0.1 * entrada})`, opacity: entrada}}>
        {titulo}
      </div>
      <div style={{height: 8, width: `${barra * (vertical ? 60 : 40)}%`, background: 'white', margin: '28px 0', borderRadius: 4}} />
      <div style={{fontSize: vertical ? 56 : 64, opacity: sub, transform: `translateY(${(1 - sub) * 40}px)`}}>{subtitulo}</div>
    </AbsoluteFill>
  );
};
