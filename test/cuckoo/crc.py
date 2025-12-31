
class CRC:
    """CRC计算类"""

    def __init__(self, polynomial, initial_value, final_xor, input_reflected=False, output_reflected=False):
        """
        初始化CRC计算器

        Args:
            polynomial: CRC多项式
            initial_value: 初始值
            final_xor: 最终异或值
            input_reflected: 输入数据是否位反转
            output_reflected: 输出结果是否位反转
        """
        self.polynomial = polynomial
        self.initial_value = initial_value
        self.final_xor = final_xor
        self.input_reflected = input_reflected
        self.output_reflected = output_reflected

        # 预计算查表法加速
        self.table = self._generate_table()

    def _generate_table(self):
        """生成CRC查表"""
        table = []
        for i in range(256):
            crc = i << (self._get_bit_width() - 8)
            for _ in range(8):
                if crc & (1 << (self._get_bit_width() - 1)):
                    crc = (crc << 1) ^ self.polynomial
                else:
                    crc <<= 1
                crc &= (1 << self._get_bit_width()) - 1
            table.append(crc)
        return table

    def _get_bit_width(self):
        """获取CRC位数"""
        if self.polynomial <= 0xFF:
            return 8
        elif self.polynomial <= 0xFFFF:
            return 16
        else:
            return 32

    def _reflect(self, data, bits):
        """位反转"""
        reflected = 0
        for i in range(bits):
            if data & (1 << i):
                reflected |= 1 << (bits - 1 - i)
        return reflected

    def calculate(self, data):
        """
        计算CRC值

        Args:
            data: 输入数据（bytes或str）

        Returns:
            CRC值
        """
        if isinstance(data, str):
            data = data.encode('utf-8')

        crc = self.initial_value

        # 使用查表法计算
        for byte in data:
            if self.input_reflected:
                byte = self._reflect(byte, 8)

            if self._get_bit_width() == 8:
                crc = self.table[(crc ^ byte) & 0xFF] & 0xFF
            elif self._get_bit_width() == 16:
                table_index = ((crc >> 8) ^ byte) & 0xFF
                crc = ((crc << 8) ^ self.table[table_index]) & 0xFFFF
            else:  # 32-bit
                table_index = ((crc >> 24) ^ byte) & 0xFF
                crc = ((crc << 8) ^ self.table[table_index]) & 0xFFFFFFFF

        if self.output_reflected:
            crc = self._reflect(crc, self._get_bit_width())

        return crc ^ self.final_xor



crc32_d32 = CRC(
    polynomial=0x04C11DB7,  # IEEE 802.3 CRC-32多项式
    initial_value=0x8EC795AD,  # 初始值（对应Verilog中的32'h8ec7_95ad）
    final_xor=0,  # 最终异或值（通常为全1）
    input_reflected=False,  # 输入数据不反转
    output_reflected=False  # 输出结果不反转
)
