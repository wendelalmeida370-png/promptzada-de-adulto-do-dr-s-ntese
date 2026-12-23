'use strict';
// cena-lugar (primeira versão): um tampo escuro e um altar; o lugar de cada povo vem a seguir.
(function (T) {
  const Lg = T.Cena.Lugar = {}; let c0, br;
  Lg.abre = c => { c0 = c; const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 10), new THREE.MeshStandardMaterial({ color: '#4a2f1c', roughness: .7 })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; c.add(m);
    const a = T.Cena.altar = new THREE.Group(); a.position.copy(T.Cena.marcas().altar); br = new THREE.MeshStandardMaterial({ color: '#8a6a3c', roughness: .5, metalness: .6, emissive: '#ff7a1a', emissiveIntensity: 0 }); const d = new THREE.Mesh(new THREE.CylinderGeometry(.6, .64, .08, 40), br); d.position.y = .04; d.receiveShadow = d.castShadow = true; a.add(d); c.add(a); };
  Lg.poe = async () => { }; Lg.quadro = () => { }; Lg.brasas = k => { br.emissiveIntensity = k * .6; };
  Lg.chama = () => ({ obj: new THREE.Group(), forca() { }, solta() { } });
})(window.T = window.T || {});
