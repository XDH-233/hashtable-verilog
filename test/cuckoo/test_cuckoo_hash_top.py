import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge

from enum import Enum
import logging
import random

from crc import crc32_d32

class HashOp(Enum):
    INSERT = 0
    DELETE = 1
    SEARCH_A = 2
    SEARCH_B = 3

class HashOperation():
    def __init__(self, op=None, data=None):
        self.op = op
        self.data = data
        self.hash_a = None
        self.hash_b = None

    def randmize(self):
        if self.op is None:
            self.op = random.choice(list(HashOp))
        if self.data is None:
            self.data = random.randint(0, (1<<32)-1)
            self.do_crc()
        return self

    def do_crc(self):
        if self.data is not None:
            data_bytes = self.data.to_bytes(4, byteorder='big', signed=False)
            data_crc = crc32_d32.calculate(data_bytes)
            self.hash_a = data_crc % 1024
            self.hash_b = data_crc >> 22

    def __str__(self):
        return f"HashOp: {self.op}, data: 0x{self.data:x}, hash_a: 0x{self.hash_a:x}, hash_b: 0x{self.hash_b:x}"



class TbCuckooHash(object):
    def __init__(self, dut):
        self.dut = dut
        self.log = logging.getLogger(f"{TbCuckooHash}")
        self.log.setLevel(logging.DEBUG)


        cocotb.start_soon(Clock(dut.clk, 2, unit="ns").start())

    async def reset(self):
        self.dut.rst_n.value = 0
        await ClockCycles(self.dut.clk, 10)
        self.dut.rst_n.value = 1
        await ClockCycles(self.dut.clk, 10)

    async def operate(self, ops):
        for op in ops:
            self.log.info(f"{op}")
            if op.op == HashOp.INSERT:
                self.dut.insert_i.value = 1
                self.dut.insert_data_i.value = op.data
                await RisingEdge(self.dut.clk)
                self.dut.insert_i.value = 0
                insert_end_o = False
                clk_cnt = 0
                while not insert_end_o:
                    await RisingEdge(self.dut.clk)
                    clk_cnt += 1
                    insert_end_o = self.dut.insert_end_o.value
                    if insert_end_o:
                        if self.dut.insert_error_o.value:
                            kicked_data = self.dut.kicked_data_o.value.to_unsigned()
                            self.log.warning(f"Insert error, kicked data: 0x{kicked_data:x}")
                        elif clk_cnt > 4:
                            self.log.info("Reinsert successfully")

            elif op.op == HashOp.DELETE:
                self.dut.delete_i.value = 1
                self.dut.delete_data_i.value = op.data
                await RisingEdge(self.dut.clk)
                self.dut.delete_i.value = 0
                await ClockCycles(self.dut.clk, 3)
                if self.dut.delete_error_o.value:
                    self.log.warning(f"Delete error")
            elif op.op == HashOp.SEARCH_A:
                self.dut.search_a_i.value = 1
                self.dut.search_a_data_i.value = op.data
                await RisingEdge(self.dut.clk)
                self.dut.search_a_i.value = 0
                await ClockCycles(self.dut.clk, 3)
                if not self.dut.search_a_exist_o.value:
                    self.log.warning(f"Search A not exist")
            elif op.op == HashOp.SEARCH_B:
                self.dut.search_b_i.value = 1
                self.dut.search_b_data_i.value = op.data
                await RisingEdge(self.dut.clk)
                self.dut.search_b_i.value = 0
                await ClockCycles(self.dut.clk, 3)
                if not self.dut.search_b_exist_o.value:
                    self.log.warning(f"Search B not exist")


@cocotb.test()
async def smoke(dut):
    tb = TbCuckooHash(dut)
    await tb.reset()
    dut.insert_i.value = 1
    dut.insert_data_i.value = 1
    await RisingEdge(dut.clk)
    dut.insert_i.value = 0
    await ClockCycles(dut.clk, 5)
    dut.search_a_i.value = 1
    dut.search_a_data_i.value = 1
    await RisingEdge(dut.clk)
    dut.search_a_i.value = 0
    await ClockCycles(dut.clk, 5)
    dut.search_b_i.value = 1
    dut.search_b_data_i.value = 1
    await RisingEdge(dut.clk)
    dut.search_b_i.value = 0
    await ClockCycles(dut.clk, 5)
    dut.delete_i.value = 1
    dut.delete_data_i.value = 1
    await RisingEdge(dut.clk)
    dut.delete_i.value = 0
    await ClockCycles(dut.clk, 5)
    dut.delete_i.value = 1
    dut.delete_data_i.value = 1
    await RisingEdge(dut.clk)
    dut.delete_i.value = 0
    await ClockCycles(dut.clk, 100)

@cocotb.test()
async def random_test(dut):
    tb = TbCuckooHash(dut)
    await tb.reset()
    ops = [ HashOperation().randmize() for _ in range(10000)]
    await tb.operate(ops)
    await ClockCycles(dut.clk, 100)

@cocotb.test()
async def duplicate(dut):
    tb = TbCuckooHash(dut)
    await tb.reset()
    insert = HashOperation(HashOp.INSERT, random.randint(0, (1<<32)-1))
    insert.do_crc()
    await tb.operate([insert, insert, insert])
    await ClockCycles(dut.clk, 100)