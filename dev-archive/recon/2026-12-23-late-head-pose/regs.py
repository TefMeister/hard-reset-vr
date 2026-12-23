# which registers does a function read before it writes them? (straight-line walk to the first ret, calls stop a register's tracking)
import sys, struct, pefile, capstone
pe = pefile.PE(sys.argv[1], fast_load=True); b = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32); md.detail = True
for va in [int(a, 16) for a in sys.argv[2:]]:
    o = pe.get_offset_from_rva(va - b); wrote = set(); need = {}; n = 0
    for i in md.disasm(bytes(pe.__data__[o:o + 0x1200]), va):
        r, w = i.regs_access(); n += 1
        for x in r:
            nm = i.reg_name(x)
            if nm in ("eax","ecx","edx","al","cl","dl") or nm.startswith("xmm"):
                if nm not in wrote and not (i.mnemonic in ("xor","xorps","pxor") and len(set(i.op_str.replace(" ","").split(","))) == 1): need.setdefault(nm, hex(i.address))
        for x in w: wrote.add(i.reg_name(x))
        if i.mnemonic == "ret" or i.mnemonic == "jmp": break
        if i.mnemonic == "call": wrote |= {"eax","ecx","edx","al","cl","dl"} | {f"xmm{k}" for k in range(8)}
    print(hex(va), n, "instructions to", hex(i.address), i.mnemonic, "| read before written:", need or "none")
