import fs from 'node:fs/promises';import sharp from 'sharp';import path from 'node:path';
const d='work/zurich/pptx-build/media';await fs.mkdir(d,{recursive:true});
for(const name of await fs.readdir(d))if(name.endsWith('.png')){
 const p=path.join(d,name);await fs.writeFile(p,await sharp(await fs.readFile(p)).resize({width:2400,height:1800,fit:'inside',withoutEnlargement:true}).png({compressionLevel:9}).toBuffer());
}
