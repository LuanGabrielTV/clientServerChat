package com.example.demo.dtos;

import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
public class MensagemDTO {
    
    String idemKey;
    String nickname;
    String conteudo;
    String timestamp;
    Long grupoId;

}
