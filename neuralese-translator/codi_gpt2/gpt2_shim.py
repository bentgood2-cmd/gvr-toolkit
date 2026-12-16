"""Install codi_gpt2_model as `codi_model` before the frozen audit modules are imported (they are not modified)."""
import sys
sys.path.insert(0, '/home/claude/codi_gpt2'); sys.path.insert(1, '/home/claude/codi_real')
import codi_gpt2_model
sys.modules['codi_model'] = codi_gpt2_model
