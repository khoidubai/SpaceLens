"""Local, image-grounded background suggestion; never observed hidden geometry."""
import hashlib
import json
import time
import re

def reviewable_answers(answers):
    from ml.defurnishing.models import FURNITURE
    rejected=[];accepted=[]
    fields=[r'\bwall\b',r'\bfloor\b',r'\b(light|lighting|daylight|sunlight|illuminated)\b']
    for i,answer in enumerate(answers):
        mentions_object=any(re.search(r'\b'+re.escape(word)+r'\b',answer,re.I) for word in FURNITURE)
        mentions_opening=bool(re.search(r'\b(door|doors|window|windows|sign)\b',answer,re.I))
        if not re.search(fields[i],answer,re.I) or mentions_object or mentions_opening:
            rejected.append(i)
        else:accepted.append(answer)
    return '; '.join(accepted),rejected


def empty_room_prompt(context):
    intent=('Empty unfurnished room, bare walls, clean floor and ceiling, continuous surfaces, '
            'matching perspective and lighting, no furniture or loose objects.')
    context=' '.join(context.split())[:120].rsplit(' ',1)[0] if len(' '.join(context.split()))>120 else ' '.join(context.split())
    return intent+(' Context: '+context if context else '')


def suggest(root,image,objects,selected_ids,metrics,update):
    import torch
    from transformers import AutoProcessor,AutoModelForVision2Seq
    from ml.defurnishing.models import Stage,release
    folder=root/'models/smolvlm-256m'
    manifest=json.loads((folder/'verified-files.json').read_text(encoding='utf-8'))
    if manifest['revision']!='d039ab0d4b9311b617e8ffec1d06c8464364aeb3':raise ValueError('Unexpected VLM revision')
    for item in manifest['files']:
        with (folder/item['path']).open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        if sha!=item['sha256']:raise ValueError('VLM checksum mismatch')
    chosen=[o for o in objects if o['id'] in selected_ids]
    if not chosen:raise ValueError('No selected objects')
    left=min(o['box'][0] for o in chosen);top=min(o['box'][1] for o in chosen)
    right=max(o['box'][2] for o in chosen);bottom=max(o['box'][3] for o in chosen)
    padding=max(right-left,bottom-top)*.75
    bounds=[max(0,int(left-padding)),max(0,int(top-padding)),min(image.width,int(right+padding)),min(image.height,int(bottom+padding))]
    marked=image.crop(bounds)
    metrics['context_crop_bounds']=bounds
    instruction='Three visual questions about visible wall,floor and lighting;no hidden-background facts.'
    with Stage('SmolVLM-256M background suggestion',metrics['stages'],update) as stage:
        start=time.perf_counter()
        processor=AutoProcessor.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
        processor.image_processor.do_image_splitting=False
        processor.image_processor.size={'longest_edge':512}
        model,info=AutoModelForVision2Seq.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
            torch_dtype=torch.bfloat16,attn_implementation='eager',output_loading_info=True)
        if any(info.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')):raise ValueError('VLM weights mismatch')
        model.eval().to('cuda')
        questions=['What color is the wall?','What does the floor look like?','Describe the lighting.']
        answers=[]
        stage.record['loading_and_preprocessing_seconds']=time.perf_counter()-start
        for question in questions:
            messages=[{'role':'user','content':[{'type':'image'},{'type':'text','text':question}]}]
            prompt=processor.apply_chat_template(messages,add_generation_prompt=True)
            inputs=processor(text=prompt,images=[marked],return_tensors='pt').to('cuda',dtype=torch.bfloat16)
            metrics['pixel_values_shape']=list(inputs['pixel_values'].shape)
            metrics['image_splitting']=processor.image_processor.do_image_splitting
            stage.inference_start()
            with torch.inference_mode():tokens=model.generate(**inputs,max_new_tokens=32,do_sample=False)
            stage.inference_end()
            answers.append(processor.batch_decode(tokens[:,inputs['input_ids'].shape[1]:],skip_special_tokens=True)[0].strip())
        text,rejected=reviewable_answers(answers)
        metrics['omitted_answer_indices']=rejected
        metrics['review_note']='Experimental VLM;answers missing the requested surface or mentioning furniture excluded. Review all remaining claims.'
        metrics['vlm_questions']=questions
        metrics['vlm_answers']=answers
        metrics['context_available']=bool(text)  # Empty context yields only the explicit user-requested intent template.
        metrics.update(vlm_model=manifest['repository'],vlm_revision=manifest['revision'],
            profile='context512-bf16-eager-3questions32tokens',background_suggestion=empty_room_prompt(text),observed_context=text,prompt_composition='fixed empty-room intent plus filtered VLM context',raw_suggestion='; '.join(answers),vlm_instruction=instruction,
            selected_ids=selected_ids,requires_user_review=True,hidden_background='unknown',strict_loading=info)
        del model,processor,inputs,tokens
    release()
