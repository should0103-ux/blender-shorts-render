# Non-Blender Departments v1

Branch: feature/non-blender-departments-training-v1

## Included
- Department 8: Audio & Sound Design
- Department 10: Editing & Final Assembly — edit decision list/timeline plan only
- Department 11: Post-production QA — review contract and gates
- Department 12: Publishing & Distribution — packaging draft only; no publishing
- Department 13: Performance Analytics — only with real supplied metrics

## Runtime
creator_studio/postproduction.py exposes run_non_blender_departments(approved_package, agent_call, performance_data=None). The caller injects a provider-neutral JSON-returning model adapter. The sequence is audio plan → editorial timeline → QA → publishing draft (only if QA passes). Analytics runs only when actual performance data is supplied.

## Deliberately deferred
Department 3A real Blender import validation; Department 4 Blender execution; Department 5 rigging/animation; Department 6 camera execution; Department 7 lighting/VFX implementation; Department 9 rendering/compositing. These require Blender integration and/or the Department 3A acceptance gate. Their existing eight-video lessons remain in shared reference knowledge but are not operationally implemented here.

## Approval boundaries
- No Blender scene or render is created.
- No final video is assembled/rendered by this module.
- No social account is accessed and nothing is published or scheduled.
- Publishing must return publish_authorized=false and requires separate explicit human approval for any future action.
- QA never passes missing artifacts; human review remains required.
- Analytics never invents missing metrics and does not infer causation from correlation.

## Validation
Run python -m unittest tests.test_postproduction -v. CI must pass on branch head before calling implementation validated. Provider credentials/adapters and real production artifacts are not included. No model-weight fine-tuning is claimed.
