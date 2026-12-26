// Runs the firmware's protocol and move logic on a PC, with virtual time.
// Each input line is a protocol line and gets the Uno's reply, except:
//   @N    let N ms pass; prints the three positions after each ms, separated by ';'
#include <iostream>
#include <string>

#include "../../firmware/joint_controller/src/protocol.h"

int main(int, char** argv) {
  Protocol uno(argv[1][0]);
  uint32_t now_ms = 0;
  int32_t counted[AXES] = {0, 0, 0};  // from the step pulses, as the motors see them
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line[0] == '@') {
      for (int n = std::stoi(line.substr(1)); n > 0; n--) {
        now_ms++;
        uno.poll(now_ms);
        for (uint32_t t = 0; t < TICKS_PER_MS; t++) {
          const uint8_t steps = uno.mover.tick();
          for (uint8_t i = 0; i < AXES; i++)
            if (steps >> i & 1) counted[i] += uno.mover.dirs() >> i & 1 ? 1 : -1;
        }
        std::cout << counted[0] << ' ' << counted[1] << ' ' << counted[2] << (n > 1 ? ";" : "");
      }
    } else {
      char text[LINE_SIZE], reply[LINE_SIZE];
      text[line.copy(text, LINE_SIZE - 1)] = 0;
      uno.handle(text, now_ms, reply);
      std::cout << reply;
    }
    std::cout << std::endl;
  }
}
