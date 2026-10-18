path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

old_p_block = """if torch.cuda.is_available():
    torch.cuda.reset_peak_memory_stats()

t_ai_start = time.perf_counter()

with pipeline:
    for s_idx, target_seq in enumerate(tracking_seqs):"""

new_p_block = """if torch.cuda.is_available():
    torch.cuda.reset_peak_memory_stats()

# Tái khởi tạo Pipeline mới để Cell 7 có thể chạy lại độc lập nhiều lần (chống lỗi 'adapter is closed' khi re-run)
active_lane_adapter = ActiveLaneAdapter(lane_model)
pipeline = IntegratedPipeline((active_lane_adapter, FrozenDetectionAdapter(), FrozenDepthTTCAdapter()))

t_ai_start = time.perf_counter()

with pipeline:
    for s_idx, target_seq in enumerate(tracking_seqs):"""

assert old_p_block in text, "old_p_block not found in text"
text = text.replace(old_p_block, new_p_block)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Added pipeline re-instantiation to Cell 7 for idempotency.")
