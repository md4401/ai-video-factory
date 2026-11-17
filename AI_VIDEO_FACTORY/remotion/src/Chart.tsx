import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

type D = {rotulo: string; valor: number};
type P = {titulo: string; dados: D[]; cor1: string; cor2: string};

// Grafico de barras animado: barras crescem com spring, valores contam de 0 ao valor final.
export const Chart: React.FC<P> = ({titulo, dados, cor1, cor2}) => {
  const frame = useCurrentFrame();
  const {fps, width, height, durationInFrames} = useVideoConfig();
  const vertical = height > width;
  const max = Math.max(...dados.map((d) => d.valor), 1);
  const titleIn = spring({frame, fps, config: {damping: 14}});
  const saida = interpolate(frame, [durationInFrames - 12, durationInFrames], [1, 0], {extrapolateLeft: 'clamp'});
  const areaH = height * (vertical ? 0.5 : 0.58);
  const barW = Math.min(220, (width * 0.8) / dados.length - 24);
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, ${cor1}, #000)`, fontFamily: 'Arial, sans-serif', color: 'white', opacity: saida}}>
      <div style={{position: 'absolute', top: height * 0.08, width: '100%', textAlign: 'center', fontSize: vertical ? 80 : 84, fontWeight: 800, opacity: titleIn, transform: `translateY(${(1 - titleIn) * 50}px)`, padding: '0 60px', boxSizing: 'border-box'}}>
        {titulo}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: height * 0.12, height: areaH, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', gap: 24}}>
        {dados.map((d, i) => {
          const p = spring({frame: frame - 12 - i * 6, fps, config: {damping: 18}});
          const h = (d.valor / max) * areaH * 0.85 * p;
          return (
            <div key={i} style={{width: barW, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end'}}>
              <div style={{fontSize: 46, fontWeight: 700, marginBottom: 10}}>{Math.round(d.valor * p).toLocaleString('pt-BR')}</div>
              <div style={{width: '100%', height: h, background: `linear-gradient(${cor2}, #ffb36b)`, borderRadius: 14}} />
              <div style={{fontSize: 32, marginTop: 14, textAlign: 'center'}}>{d.rotulo}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
