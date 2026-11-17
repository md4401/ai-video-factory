import React from 'react';
import {Composition} from 'remotion';
import {Motion} from './Motion';
import {Chart} from './Chart';

const common = {cor1: '#0b1026', cor2: '#ff6a3d', duracao: 5, largura: 1920, altura: 1080};
const meta = ({props}: {props: any}) => ({
  durationInFrames: Math.max(30, Math.round(props.duracao * 30)),
  width: props.largura,
  height: props.altura,
});

export const Root: React.FC = () => (
  <>
    <Composition id="Motion" component={Motion as any} durationInFrames={150} fps={30} width={1920} height={1080}
      defaultProps={{...common, titulo: 'AI Video Factory', subtitulo: 'Motion graphics com Remotion'}} calculateMetadata={meta} />
    <Composition id="Chart" component={Chart as any} durationInFrames={150} fps={30} width={1920} height={1080}
      defaultProps={{...common, titulo: 'Crescimento', dados: [{rotulo: '2023', valor: 20}, {rotulo: '2024', valor: 55}, {rotulo: '2025', valor: 90}]}} calculateMetadata={meta} />
  </>
);
