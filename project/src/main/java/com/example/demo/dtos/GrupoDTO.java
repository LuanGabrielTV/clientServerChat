package com.example.demo.dtos;

import java.util.List;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
public class GrupoDTO {
     
    String nome;
    List<MensagemDTO> mensagens;

}
