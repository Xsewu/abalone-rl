import"./chunk-LYMS7WDJ.js";import"./chunk-7FSFDK4E.js";import"./chunk-3WT3E6D7.js";import"./chunk-JTBODENQ.js";import{a as e}from"./chunk-L3UYHT7M.js";import"./chunk-CQW36DUR.js";var o="volumetricLightingRenderVolumeVertexShader",r=`#include<__decl__sceneVertex>
#include<__decl__meshVertex>
attribute vec3 position;varying vec4 vWorldPos;void main(void) {vec4 worldPos=world*vec4(position,1.0);vWorldPos=worldPos;gl_Position=viewProjection*worldPos;}
`;e.ShadersStore[o]||(e.ShadersStore[o]=r);var c={name:o,shader:r};export{c as volumetricLightingRenderVolumeVertexShader};
